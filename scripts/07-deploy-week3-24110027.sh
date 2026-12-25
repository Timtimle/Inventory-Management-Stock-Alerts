#!/usr/bin/env bash
# ==============================================================================
# Script 07: Triển khai Tuần 3 (24110027 - Mai Anh Khoa)
#   1. Cập nhật Foundation stack (xuất PrivateRouteTableId)
#   2. Khởi động RDS nếu đang dừng, kiểm tra Change Set không làm thay thế RDS
#   3. Bật cấu hình bảo mật/giám sát/backup Tuần 3 trên Backend (EnableWeek3=true,
#      IAM SigV4, Throttling 10/20, TLS rds.force_ssl=1 + CA bundle, Backup 7 ngày,
#      CloudWatch Alarms cho RDS CPU & FreeStorageSpace)
#   4. Khởi tạo role PostgreSQL chỉ đọc inv_report_reader qua API SigV4
#   5. Đóng gói & triển khai stack báo cáo RDS (week3-reports-rds-24110027.yaml)
#      với ScheduleState=DISABLED ban đầu để kiểm soát kiểm thử
# ==============================================================================
set -euo pipefail

REGION="${AWS_REGION:-us-east-1}"
EXPECTED_ACCOUNT="${EXPECTED_ACCOUNT:-595433644752}"
ENV_TAG="${ENV_TAG:-dev}"
WEEK1_STACK="${WEEK1_STACK:-inv-alerts-week1-24110027}"
WEEK2_STACK="${WEEK2_STACK:-inv-alerts-week2-24110027}"
WEEK3_REPORT_STACK="${WEEK3_REPORT_STACK:-inv-alerts-week3-reports-24110027}"
DB_IDENTIFIER="${DB_IDENTIFIER:-inv-alerts-${ENV_TAG}-pg}"

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
ACCOUNT_ID="$(aws sts get-caller-identity --query 'Account' --output text)"

if [[ "$ACCOUNT_ID" != "$EXPECTED_ACCOUNT" ]]; then
  echo "[LỖI] Sai AWS Account! Hiện tại=${ACCOUNT_ID}, kỳ vọng=${EXPECTED_ACCOUNT}"
  exit 1
fi

if [[ "$REGION" != "us-east-1" && "$REGION" != "us-west-2" ]]; then
  echo "[LỖI] Chỉ cho phép us-east-1 hoặc us-west-2!"
  exit 1
fi

# Đọc mật khẩu RDS hiện có từ cấu hình Lambda tuần 2 nếu chưa truyền biến môi trường (không in ra màn hình)
if [[ -z "${DB_PASSWORD:-}" ]]; then
  DB_PASSWORD="$(aws lambda get-function-configuration \
    --region "$REGION" \
    --function-name "inv-alerts-${ENV_TAG}-api" \
    --query 'Environment.Variables.DB_PASSWORD' \
    --output text)"
fi
if [[ -z "$DB_PASSWORD" || "$DB_PASSWORD" == "None" ]]; then
  echo "[LỖI] Không tìm thấy DB_PASSWORD. Vui lòng export DB_PASSWORD trước khi chạy."
  exit 1
fi

# Tạo mật khẩu ngẫu nhiên cho tài khoản DB chỉ đọc nếu chưa truyền
if [[ -z "${READER_PASSWORD:-}" ]]; then
  READER_PASSWORD="$(python3 -c "import secrets,string; a=string.ascii_letters+string.digits; print(''.join(secrets.choice(a) for _ in range(28)))")"
fi

get_output() {
  aws cloudformation describe-stacks --region "$REGION" --stack-name "$1" \
    --query "Stacks[0].Outputs[?OutputKey=='$2'].OutputValue" --output text
}

echo "======================================================================"
echo "  TRIỂN KHAI TUẦN 3 (24110027) - ACCOUNT ${ACCOUNT_ID} (${REGION})"
echo "======================================================================"

echo "1) Kiểm tra hợp lệ 3 CloudFormation templates..."
for tpl in foundation-vpc-s3.yaml week2-rds-lambda-apigw.yaml week3-reports-rds-24110027.yaml; do
  aws cloudformation validate-template \
    --region "$REGION" \
    --template-body "file://${ROOT_DIR}/infra/${tpl}" >/dev/null
  echo "   [VALID] infra/${tpl}"
done

echo "2) Cập nhật Foundation stack '${WEEK1_STACK}' để xuất PrivateRouteTableId..."
aws cloudformation deploy \
  --region "$REGION" \
  --stack-name "$WEEK1_STACK" \
  --template-file "${ROOT_DIR}/infra/foundation-vpc-s3.yaml" \
  --no-fail-on-empty-changeset \
  --tags Project=InventoryStockAlerts Owner=24110027 Environment="$ENV_TAG" Week=Week3

VPC_ID="$(get_output "$WEEK1_STACK" VpcId)"
PRIV_SUBNETS="$(get_output "$WEEK1_STACK" PrivateSubnetIds)"
PRIV_RT_ID="$(get_output "$WEEK1_STACK" PrivateRouteTableId)"
S3_BUCKET="$(get_output "$WEEK1_STACK" ReportsBucketName)"

echo "   -> VPC=${VPC_ID} | PrivateRT=${PRIV_RT_ID} | StagingBucket=${S3_BUCKET}"

echo "3) Kiểm tra trạng thái RDS '${DB_IDENTIFIER}'..."
RDS_STATUS="$(aws rds describe-db-instances --region "$REGION" --db-instance-identifier "$DB_IDENTIFIER" \
  --query 'DBInstances[0].DBInstanceStatus' --output text)"
echo "   -> Trạng thái hiện tại: ${RDS_STATUS}"
if [[ "$RDS_STATUS" == "stopped" ]]; then
  echo "   -> Đang khởi động lại RDS để cập nhật cấu hình Tuần 3..."
  aws rds start-db-instance --region "$REGION" --db-instance-identifier "$DB_IDENTIFIER" >/dev/null
fi
if [[ "$RDS_STATUS" != "available" ]]; then
  echo "   -> Đang đợi RDS chuyển sang 'available'..."
  aws rds wait db-instance-available --region "$REGION" --db-instance-identifier "$DB_IDENTIFIER"
fi

BUILD_DIR="$(mktemp -d)"
trap 'rm -rf "$BUILD_DIR"' EXIT

echo "4) Tải RDS CA bundle và đóng gói Lambda API + Lambda Report..."
CA_PEM="${BUILD_DIR}/global-bundle.pem"
curl -fsSL https://truststore.pki.rds.amazonaws.com/global/global-bundle.pem -o "$CA_PEM"

API_BUILD="${BUILD_DIR}/api"
mkdir -p "$API_BUILD"
python3 -m pip install -q -r "${ROOT_DIR}/src/lambda_api/requirements.txt" -t "$API_BUILD"
cp "${ROOT_DIR}/src/lambda_api/handler.py" "${API_BUILD}/handler.py"
cp "$CA_PEM" "${API_BUILD}/global-bundle.pem"
(cd "$API_BUILD" && zip -qr "${BUILD_DIR}/lambda_api.zip" .)

RPT_BUILD="${BUILD_DIR}/report"
mkdir -p "$RPT_BUILD"
python3 -m pip install -q -r "${ROOT_DIR}/src/lambda_report/requirements.txt" -t "$RPT_BUILD"
cp "${ROOT_DIR}/src/lambda_report/handler.py" "${RPT_BUILD}/handler.py"
cp "${ROOT_DIR}/src/lambda_report/rds_report.py" "${RPT_BUILD}/rds_report.py"
cp "$CA_PEM" "${RPT_BUILD}/global-bundle.pem"
(cd "$RPT_BUILD" && zip -qr "${BUILD_DIR}/lambda_report_rds.zip" .)

TS_TAG="$(date -u +%Y%m%d%H%M%S)"
API_KEY="artifacts/week3/lambda_api_${TS_TAG}.zip"
RPT_KEY="artifacts/week3/lambda_report_rds_${TS_TAG}.zip"

aws s3 cp "${BUILD_DIR}/lambda_api.zip" "s3://${S3_BUCKET}/${API_KEY}" --region "$REGION" >/dev/null
aws s3 cp "${BUILD_DIR}/lambda_report_rds.zip" "s3://${S3_BUCKET}/${RPT_KEY}" --region "$REGION" >/dev/null
echo "   -> Đã tải lên s3://${S3_BUCKET}/${API_KEY} và ${RPT_KEY}"

echo "5) Tạo Change Set kiểm tra an toàn cho '${WEEK2_STACK}' (đảm bảo không Replace RDS)..."
CS_NAME="week3-hardening-${TS_TAG}"
ENV_TAG="$ENV_TAG" VPC_ID="$VPC_ID" PRIV_SUBNETS="$PRIV_SUBNETS" \
DB_PASSWORD="$DB_PASSWORD" S3_BUCKET="$S3_BUCKET" API_KEY="$API_KEY" \
python3 - "${BUILD_DIR}/cs-params.json" <<'PY'
import json, os, sys
params = [
    {"ParameterKey": "EnableWeek3", "ParameterValue": "true"},
    {"ParameterKey": "Environment", "ParameterValue": os.environ["ENV_TAG"]},
    {"ParameterKey": "VpcId", "ParameterValue": os.environ["VPC_ID"]},
    {"ParameterKey": "PrivateSubnetIds", "ParameterValue": os.environ["PRIV_SUBNETS"]},
    {"ParameterKey": "DbPassword", "ParameterValue": os.environ["DB_PASSWORD"]},
    {"ParameterKey": "LambdaCodeS3Bucket", "ParameterValue": os.environ["S3_BUCKET"]},
    {"ParameterKey": "LambdaCodeS3Key", "ParameterValue": os.environ["API_KEY"]},
]
with open(sys.argv[1], "w", encoding="utf-8") as fh:
    json.dump(params, fh)
PY
aws cloudformation create-change-set \
  --region "$REGION" \
  --stack-name "$WEEK2_STACK" \
  --change-set-name "$CS_NAME" \
  --template-body "file://${ROOT_DIR}/infra/week2-rds-lambda-apigw.yaml" \
  --parameters "file://${BUILD_DIR}/cs-params.json" \
  --tags Key=Project,Value=InventoryStockAlerts Key=Owner,Value=24110027 Key=Environment,Value="$ENV_TAG" Key=Week,Value=Week3 >/dev/null

aws cloudformation wait change-set-create-complete \
  --region "$REGION" --stack-name "$WEEK2_STACK" --change-set-name "$CS_NAME" || true

aws cloudformation describe-change-set \
  --region "$REGION" --stack-name "$WEEK2_STACK" --change-set-name "$CS_NAME" \
  --query 'Changes[].ResourceChange.{LogicalId:LogicalResourceId,Type:ResourceType,Action:Action,Replacement:Replacement}' \
  --output table

RDS_REPLACE="$(aws cloudformation describe-change-set \
  --region "$REGION" --stack-name "$WEEK2_STACK" --change-set-name "$CS_NAME" \
  --query "Changes[?ResourceChange.LogicalResourceId=='InventoryRDS'].ResourceChange.Replacement | [0]" \
  --output text)"
if [[ "$RDS_REPLACE" == "True" || "$RDS_REPLACE" == "Conditional" ]]; then
  echo "[LỖI AN TOÀN] Change Set báo InventoryRDS Replacement=${RDS_REPLACE}! Dừng ngay để bảo vệ dữ liệu."
  exit 1
fi

echo "6) Thực thi Change Set cập nhật Backend sang cấu hình Tuần 3..."
aws cloudformation execute-change-set \
  --region "$REGION" --stack-name "$WEEK2_STACK" --change-set-name "$CS_NAME"
aws cloudformation wait stack-update-complete \
  --region "$REGION" --stack-name "$WEEK2_STACK"

PARAM_STATUS="$(aws rds describe-db-instances --region "$REGION" --db-instance-identifier "$DB_IDENTIFIER" \
  --query 'DBInstances[0].DBParameterGroups[0].ParameterApplyStatus' --output text)"
echo "   -> RDS ParameterApplyStatus = ${PARAM_STATUS}"
if [[ "$PARAM_STATUS" == "pending-reboot" ]]; then
  echo "   -> Khởi động lại RDS để áp dụng hiệu lực rds.force_ssl=1..."
  aws rds reboot-db-instance --region "$REGION" --db-instance-identifier "$DB_IDENTIFIER" >/dev/null
  aws rds wait db-instance-available --region "$REGION" --db-instance-identifier "$DB_IDENTIFIER"
  echo "   -> Sau reboot ParameterApplyStatus = $(aws rds describe-db-instances --region "$REGION" --db-instance-identifier "$DB_IDENTIFIER" --query 'DBInstances[0].DBParameterGroups[0].ParameterApplyStatus' --output text)"
fi

API_URL="$(get_output "$WEEK2_STACK" ApiEndpointUrl)"
LAMBDA_SG="$(get_output "$WEEK2_STACK" LambdaSecurityGroupId)"
RDS_ENDPOINT="$(get_output "$WEEK2_STACK" RdsEndpoint)"

echo "7) Khởi tạo database schema và tạo tài khoản chỉ đọc 'inv_report_reader' qua API SigV4..."
API_URL="$API_URL" python3 "${ROOT_DIR}/scripts/08-test-week3-api-24110027.py"
API_URL="$API_URL" READER_PASSWORD="$READER_PASSWORD" python3 "${ROOT_DIR}/scripts/08-test-week3-api-24110027.py" reader

ALARM_TOPIC="${ALARM_TOPIC_ARN:-}"
if [[ -z "$ALARM_TOPIC" ]]; then
  ALARM_TOPIC="$(aws sns list-topics --region "$REGION" \
    --query "Topics[?ends_with(TopicArn, ':inv-alerts-dev-low-stock')].TopicArn | [0]" --output text)"
  [[ "$ALARM_TOPIC" == "None" ]] && ALARM_TOPIC=""
fi

echo "8) Triển khai Stack Báo cáo RDS '${WEEK3_REPORT_STACK}' (ScheduleState=DISABLED)..."
aws cloudformation deploy \
  --region "$REGION" \
  --stack-name "$WEEK3_REPORT_STACK" \
  --template-file "${ROOT_DIR}/infra/week3-reports-rds-24110027.yaml" \
  --no-fail-on-empty-changeset \
  --parameter-overrides \
    Environment="$ENV_TAG" \
    VpcId="$VPC_ID" \
    PrivateSubnetIds="$PRIV_SUBNETS" \
    PrivateRouteTableId="$PRIV_RT_ID" \
    LambdaSecurityGroupId="$LAMBDA_SG" \
    RdsEndpoint="$RDS_ENDPOINT" \
    ReaderPassword="$READER_PASSWORD" \
    ArtifactBucket="$S3_BUCKET" \
    ArtifactKey="$RPT_KEY" \
    ScheduleState="DISABLED" \
    AlarmTopicArn="$ALARM_TOPIC" \
  --tags Project=InventoryStockAlerts Owner=24110027 Environment="$ENV_TAG" Week=Week3

echo "9) Outputs của Stack Báo cáo Tuần 3:"
aws cloudformation describe-stacks \
  --region "$REGION" --stack-name "$WEEK3_REPORT_STACK" \
  --query "Stacks[0].Outputs[].{Key:OutputKey,Value:OutputValue}" \
  --output table
