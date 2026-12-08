#!/usr/bin/env bash
# ==============================================================================
# Script 02: Khởi tạo hạ tầng nền tảng Tuần 1 (VPC đa AZ + S3 Bucket) và gắn Tag
# Đề tài : Inventory management system with stock alerts
# SV     : Mai Anh Khoa (MSSV: 24110027)
# Tuân thủ:
#   - Chỉ dùng Region us-east-1 (hoặc us-west-2)
#   - Không tạo IAM User/Role mới
#   - Gắn đầy đủ Tag bắt buộc: Project, Owner (+ Environment, Week, Name)
#   - Bật S3 Versioning + SSE-S3 + Block Public Access (phục vụ DR & bảo mật)
# ==============================================================================
set -euo pipefail

# ---- Cấu hình chung ----
REGION="${AWS_REGION:-us-east-1}"
PROJECT_TAG="InventoryStockAlerts"
OWNER_TAG="24110027"
ENV_TAG="${ENV_TAG:-dev}"
WEEK_TAG="Week1"

VPC_CIDR="10.0.0.0/16"
PUB_SUBNET_1_CIDR="10.0.1.0/24"
PUB_SUBNET_2_CIDR="10.0.2.0/24"
PRIV_SUBNET_1_CIDR="10.0.11.0/24"
PRIV_SUBNET_2_CIDR="10.0.12.0/24"

AZ1="${REGION}a"
AZ2="${REGION}b"

STATE_FILE="$(dirname "$0")/.week1-state.env"

if [[ "$REGION" != "us-east-1" && "$REGION" != "us-west-2" ]]; then
  echo "[LỖI] Chỉ được dùng region us-east-1 hoặc us-west-2! Region hiện tại: $REGION"
  exit 1
fi

ACCOUNT_ID="$(aws sts get-caller-identity --query 'Account' --output text)"
BUCKET_NAME="inv-alerts-reports-${ENV_TAG}-${OWNER_TAG}-${ACCOUNT_ID}"

echo "======================================================================"
echo "  KHỞI TẠO VPC & S3 BẰNG AWS CLI - SV: ${OWNER_TAG}"
echo "======================================================================"
echo "[Timestamp UTC] : $(date -u '+%Y-%m-%d %H:%M:%S UTC')"
echo "[Account ID]    : ${ACCOUNT_ID}"
echo "[Region]        : ${REGION} (AZs: ${AZ1}, ${AZ2})"
echo "[Tags chuẩn]    : Project=${PROJECT_TAG}, Owner=${OWNER_TAG}, Environment=${ENV_TAG}"
echo ""

tag_ec2() {
  local resource_id="$1"
  local name_val="$2"
  aws ec2 create-tags \
    --region "$REGION" \
    --resources "$resource_id" \
    --tags \
      "Key=Name,Value=${name_val}" \
      "Key=Project,Value=${PROJECT_TAG}" \
      "Key=Owner,Value=${OWNER_TAG}" \
      "Key=Environment,Value=${ENV_TAG}" \
      "Key=Week,Value=${WEEK_TAG}"
}

# 1. Tạo Custom VPC
echo "1) Đang tạo Custom VPC (${VPC_CIDR})..."
VPC_ID="$(aws ec2 create-vpc \
  --region "$REGION" \
  --cidr-block "$VPC_CIDR" \
  --query 'Vpc.VpcId' \
  --output text)"
aws ec2 modify-vpc-attribute --region "$REGION" --vpc-id "$VPC_ID" --enable-dns-support '{"Value":true}'
aws ec2 modify-vpc-attribute --region "$REGION" --vpc-id "$VPC_ID" --enable-dns-hostnames '{"Value":true}'
tag_ec2 "$VPC_ID" "inv-alerts-${ENV_TAG}-vpc"
echo "   -> VPC_ID = ${VPC_ID}"

# 2. Tạo Internet Gateway và gắn vào VPC
echo "2) Đang tạo và gắn Internet Gateway..."
IGW_ID="$(aws ec2 create-internet-gateway \
  --region "$REGION" \
  --query 'InternetGateway.InternetGatewayId' \
  --output text)"
aws ec2 attach-internet-gateway --region "$REGION" --internet-gateway-id "$IGW_ID" --vpc-id "$VPC_ID"
tag_ec2 "$IGW_ID" "inv-alerts-${ENV_TAG}-igw"
echo "   -> IGW_ID = ${IGW_ID}"

# 3. Tạo 2 Public Subnets và 2 Private Subnets trên 2 AZ (sẵn sàng cho RDS Multi-AZ)
echo "3) Đang tạo 2 Public Subnets và 2 Private Subnets trên ${AZ1} & ${AZ2}..."
PUB_SUBNET_1="$(aws ec2 create-subnet --region "$REGION" --vpc-id "$VPC_ID" --cidr-block "$PUB_SUBNET_1_CIDR" --availability-zone "$AZ1" --query 'Subnet.SubnetId' --output text)"
aws ec2 modify-subnet-attribute --region "$REGION" --subnet-id "$PUB_SUBNET_1" --map-public-ip-on-launch
tag_ec2 "$PUB_SUBNET_1" "inv-alerts-${ENV_TAG}-public-1a"

PUB_SUBNET_2="$(aws ec2 create-subnet --region "$REGION" --vpc-id "$VPC_ID" --cidr-block "$PUB_SUBNET_2_CIDR" --availability-zone "$AZ2" --query 'Subnet.SubnetId' --output text)"
aws ec2 modify-subnet-attribute --region "$REGION" --subnet-id "$PUB_SUBNET_2" --map-public-ip-on-launch
tag_ec2 "$PUB_SUBNET_2" "inv-alerts-${ENV_TAG}-public-1b"

PRIV_SUBNET_1="$(aws ec2 create-subnet --region "$REGION" --vpc-id "$VPC_ID" --cidr-block "$PRIV_SUBNET_1_CIDR" --availability-zone "$AZ1" --query 'Subnet.SubnetId' --output text)"
tag_ec2 "$PRIV_SUBNET_1" "inv-alerts-${ENV_TAG}-private-1a"

PRIV_SUBNET_2="$(aws ec2 create-subnet --region "$REGION" --vpc-id "$VPC_ID" --cidr-block "$PRIV_SUBNET_2_CIDR" --availability-zone "$AZ2" --query 'Subnet.SubnetId' --output text)"
tag_ec2 "$PRIV_SUBNET_2" "inv-alerts-${ENV_TAG}-private-1b"

echo "   -> Public Subnets  : ${PUB_SUBNET_1} (${AZ1}), ${PUB_SUBNET_2} (${AZ2})"
echo "   -> Private Subnets : ${PRIV_SUBNET_1} (${AZ1}), ${PRIV_SUBNET_2} (${AZ2})"

# 4. Tạo Public Route Table và Private Route Table
echo "4) Đang cấu hình Route Tables..."
PUB_RT_ID="$(aws ec2 create-route-table --region "$REGION" --vpc-id "$VPC_ID" --query 'RouteTable.RouteTableId' --output text)"
tag_ec2 "$PUB_RT_ID" "inv-alerts-${ENV_TAG}-public-rt"
aws ec2 create-route --region "$REGION" --route-table-id "$PUB_RT_ID" --destination-cidr-block "0.0.0.0/0" --gateway-id "$IGW_ID" >/dev/null
aws ec2 associate-route-table --region "$REGION" --route-table-id "$PUB_RT_ID" --subnet-id "$PUB_SUBNET_1" >/dev/null
aws ec2 associate-route-table --region "$REGION" --route-table-id "$PUB_RT_ID" --subnet-id "$PUB_SUBNET_2" >/dev/null

PRIV_RT_ID="$(aws ec2 create-route-table --region "$REGION" --vpc-id "$VPC_ID" --query 'RouteTable.RouteTableId' --output text)"
tag_ec2 "$PRIV_RT_ID" "inv-alerts-${ENV_TAG}-private-rt"
aws ec2 associate-route-table --region "$REGION" --route-table-id "$PRIV_RT_ID" --subnet-id "$PRIV_SUBNET_1" >/dev/null
aws ec2 associate-route-table --region "$REGION" --route-table-id "$PRIV_RT_ID" --subnet-id "$PRIV_SUBNET_2" >/dev/null
echo "   -> Public RT = ${PUB_RT_ID} | Private RT = ${PRIV_RT_ID}"

# 5. Tạo Amazon S3 Bucket lưu báo cáo PDF/CSV + Versioning + Encryption + Block Public Access + Tags
echo "5) Đang tạo S3 Bucket (${BUCKET_NAME}) và cấu hình bảo mật/DR..."
if [[ "$REGION" == "us-east-1" ]]; then
  aws s3api create-bucket --bucket "$BUCKET_NAME" --region "$REGION" >/dev/null
else
  aws s3api create-bucket \
    --bucket "$BUCKET_NAME" \
    --region "$REGION" \
    --create-bucket-configuration "LocationConstraint=${REGION}" >/dev/null
fi

# Bật Block All Public Access
aws s3api put-public-access-block \
  --bucket "$BUCKET_NAME" \
  --public-access-block-configuration \
    "BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true"

# Bật S3 Versioning (đáp ứng yêu cầu Disaster Recovery cho kho báo cáo)
aws s3api put-bucket-versioning \
  --bucket "$BUCKET_NAME" \
  --versioning-configuration "Status=Enabled"

# Bật mã hóa mặc định SSE-S3 (AES256)
aws s3api put-bucket-encryption \
  --bucket "$BUCKET_NAME" \
  --server-side-encryption-configuration \
    '{"Rules":[{"ApplyServerSideEncryptionByDefault":{"SSEAlgorithm":"AES256"}}]}'

# Gắn Tag chuẩn lên S3 Bucket
aws s3api put-bucket-tagging \
  --bucket "$BUCKET_NAME" \
  --tagging "TagSet=[{Key=Name,Value=${BUCKET_NAME}},{Key=Project,Value=${PROJECT_TAG}},{Key=Owner,Value=${OWNER_TAG}},{Key=Environment,Value=${ENV_TAG}},{Key=Week,Value=${WEEK_TAG}}]"

# Tạo thư mục prefix mẫu để kiểm chứng hoạt động S3 & Versioning
aws s3api put-object --bucket "$BUCKET_NAME" --key "reports/weekly/" >/dev/null
echo "Inventory report placeholder - Owner: ${OWNER_TAG} - Created: $(date -u '+%Y-%m-%d %H:%M:%S UTC')" \
  | aws s3 cp - "s3://${BUCKET_NAME}/reports/weekly/sample-check.txt" >/dev/null

# Lưu trạng thái để script cleanup dọn sạch sau phiên làm việc
cat > "$STATE_FILE" <<EOF
REGION=${REGION}
ACCOUNT_ID=${ACCOUNT_ID}
VPC_ID=${VPC_ID}
IGW_ID=${IGW_ID}
PUB_SUBNET_1=${PUB_SUBNET_1}
PUB_SUBNET_2=${PUB_SUBNET_2}
PRIV_SUBNET_1=${PRIV_SUBNET_1}
PRIV_SUBNET_2=${PRIV_SUBNET_2}
PUB_RT_ID=${PUB_RT_ID}
PRIV_RT_ID=${PRIV_RT_ID}
BUCKET_NAME=${BUCKET_NAME}
EOF

echo ""
echo "======================================================================"
echo "  XÁC MINH TÀI NGUYÊN & TAGS (Chụp màn hình phần này làm minh chứng)"
echo "======================================================================"
echo "[Account ID]: ${ACCOUNT_ID} | [Region]: ${REGION} | [UTC]: $(date -u '+%Y-%m-%d %H:%M:%S UTC')"
echo ""
echo "--- VPC ---"
aws ec2 describe-vpcs \
  --region "$REGION" \
  --vpc-ids "$VPC_ID" \
  --query "Vpcs[].{VpcId:VpcId,Cidr:CidrBlock,Project:Tags[?Key=='Project']|[0].Value,Owner:Tags[?Key=='Owner']|[0].Value,Name:Tags[?Key=='Name']|[0].Value}" \
  --output table

echo "--- Subnets ---"
aws ec2 describe-subnets \
  --region "$REGION" \
  --filters "Name=vpc-id,Values=${VPC_ID}" \
  --query "Subnets[].{SubnetId:SubnetId,AZ:AvailabilityZone,Cidr:CidrBlock,Name:Tags[?Key=='Name']|[0].Value,Owner:Tags[?Key=='Owner']|[0].Value}" \
  --output table

echo "--- S3 Bucket, Versioning & Tags ---"
aws s3api get-bucket-versioning --bucket "$BUCKET_NAME" --output table
aws s3api get-bucket-tagging --bucket "$BUCKET_NAME" --output table
aws s3 ls "s3://${BUCKET_NAME}/reports/weekly/"
echo ""
echo "[OK] Đã lưu thông tin tài nguyên vào: ${STATE_FILE}"
echo "     Khi kết thúc phiên lab, chạy: ./scripts/03-cleanup-week1.sh"
