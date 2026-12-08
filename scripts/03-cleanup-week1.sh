#!/usr/bin/env bash
# ==============================================================================
# Script 03: Dọn dẹp toàn bộ tài nguyên VPC & S3 sau mỗi phiên AWS Learner Lab
# Đề tài : Inventory management system with stock alerts
# SV     : Mai Anh Khoa (MSSV: 24110027)
# ==============================================================================
set -euo pipefail

STATE_FILE="$(dirname "$0")/.week1-state.env"

if [[ ! -f "$STATE_FILE" ]]; then
  echo "[LỖI] Không tìm thấy tệp trạng thái ${STATE_FILE}."
  echo "      Hãy chạy 02-create-vpc-s3.sh trước hoặc kiểm tra lại thư mục."
  exit 1
fi

# shellcheck disable=SC1090
source "$STATE_FILE"

echo "======================================================================"
echo "  DỌN DẸP TÀI NGUYÊN TUẦN 1 - SV: 24110027"
echo "  Account: ${ACCOUNT_ID} | Region: ${REGION}"
echo "  UTC    : $(date -u '+%Y-%m-%d %H:%M:%S UTC')"
echo "======================================================================"

# 1. Xóa sạch mọi version & delete marker trong S3 Bucket rồi xóa Bucket
echo "1) Đang làm rỗng (kể cả Versioning) và xóa S3 Bucket: ${BUCKET_NAME}..."
if aws s3api head-bucket --bucket "$BUCKET_NAME" 2>/dev/null; then
  # Xóa tất cả các phiên bản object
  VERSIONS_JSON="$(aws s3api list-object-versions --bucket "$BUCKET_NAME" --query '{Objects: Versions[].{Key:Key,VersionId:VersionId}}' --output json)"
  if [[ "$VERSIONS_JSON" != *'"Objects": null'* && "$VERSIONS_JSON" != *'"Objects": []'* ]]; then
    aws s3api delete-objects --bucket "$BUCKET_NAME" --delete "$VERSIONS_JSON" >/dev/null
  fi
  # Xóa tất cả các delete markers
  MARKERS_JSON="$(aws s3api list-object-versions --bucket "$BUCKET_NAME" --query '{Objects: DeleteMarkers[].{Key:Key,VersionId:VersionId}}' --output json)"
  if [[ "$MARKERS_JSON" != *'"Objects": null'* && "$MARKERS_JSON" != *'"Objects": []'* ]]; then
    aws s3api delete-objects --bucket "$BUCKET_NAME" --delete "$MARKERS_JSON" >/dev/null
  fi
  aws s3api delete-bucket --bucket "$BUCKET_NAME" --region "$REGION"
  echo "   [OK] Đã xóa S3 Bucket ${BUCKET_NAME}."
else
  echo "   [BỎ QUA] Bucket ${BUCKET_NAME} không tồn tại."
fi

# 2. Gỡ liên kết và xóa Route Tables tùy chỉnh
echo "2) Đang gỡ liên kết và xóa Route Tables..."
for rt in "$PUB_RT_ID" "$PRIV_RT_ID"; do
  ASSOC_IDS="$(aws ec2 describe-route-tables --region "$REGION" --route-table-ids "$rt" --query 'RouteTables[].Associations[?!Main].RouteTableAssociationId' --output text 2>/dev/null || true)"
  for assoc in $ASSOC_IDS; do
    aws ec2 disassociate-route-table --region "$REGION" --association-id "$assoc" || true
  done
  aws ec2 delete-route-table --region "$REGION" --route-table-id "$rt" 2>/dev/null || true
done

# 3. Xóa 4 Subnets
echo "3) Đang xóa các Subnets..."
for subnet in "$PUB_SUBNET_1" "$PUB_SUBNET_2" "$PRIV_SUBNET_1" "$PRIV_SUBNET_2"; do
  aws ec2 delete-subnet --region "$REGION" --subnet-id "$subnet" 2>/dev/null || true
done

# 4. Gỡ và xóa Internet Gateway
echo "4) Đang gỡ và xóa Internet Gateway (${IGW_ID})..."
aws ec2 detach-internet-gateway --region "$REGION" --internet-gateway-id "$IGW_ID" --vpc-id "$VPC_ID" 2>/dev/null || true
aws ec2 delete-internet-gateway --region "$REGION" --internet-gateway-id "$IGW_ID" 2>/dev/null || true

# 5. Xóa VPC
echo "5) Đang xóa VPC (${VPC_ID})..."
aws ec2 delete-vpc --region "$REGION" --vpc-id "$VPC_ID" 2>/dev/null || true

rm -f "$STATE_FILE"
echo ""
echo "[OK] Đã dọn dẹp hoàn toàn tài nguyên Tuần 1 để bảo toàn ngân sách Learner Lab!"
