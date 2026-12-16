#!/usr/bin/env bash
# ==============================================================================
# Script 04: Đóng gói Lambda API + Triển khai CloudFormation Tuần 2
#            (RDS PostgreSQL trong Private Subnets + Lambda + HTTP API Gateway)
# Đề tài : Inventory management system with stock alerts
# SV     : Mai Anh Khoa (MSSV: 24110027) - Tuần 2
# Cách chạy trên AWS CloudShell:
#   export DB_PASSWORD='YourStrongPassword123'
#   chmod +x scripts/04-deploy-week2.sh
#   ./scripts/04-deploy-week2.sh
# ==============================================================================
set -euo pipefail

REGION="${AWS_REGION:-us-east-1}"
ENV_TAG="${ENV_TAG:-dev}"
STACK_NAME="${STACK_NAME:-inv-alerts-week2-24110027}"
WEEK1_STACK="${WEEK1_STACK:-inv-alerts-week1-24110027}"
DB_PASSWORD="${DB_PASSWORD:-}"

if [[ "$REGION" != "us-east-1" && "$REGION" != "us-west-2" ]]; then
  echo "[LỖI] Chỉ được dùng region us-east-1 hoặc us-west-2!"
  exit 1
fi

if [[ -z "$DB_PASSWORD" || ${#DB_PASSWORD} -lt 8 ]]; then
  echo "[LỖI] Vui lòng đặt biến môi trường DB_PASSWORD (tối thiểu 8 ký tự):"
  echo "  export DB_PASSWORD='InvStrongPass2026'"
  exit 1
fi

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
ACCOUNT_ID="$(aws sts get-caller-identity --query 'Account' --output text)"

# Lấy VPC ID, Private Subnets và S3 Bucket từ Stack Tuần 1 (nếu có)
VPC_ID="$(aws cloudformation describe-stacks --region "$REGION" --stack-name "$WEEK1_STACK" \
  --query "Stacks[0].Outputs[?OutputKey=='VpcId'].OutputValue" --output text 2>/dev/null || echo "vpc-0c30f052238001093")"
PRIV_SUBNETS="$(aws cloudformation describe-stacks --region "$REGION" --stack-name "$WEEK1_STACK" \
  --query "Stacks[0].Outputs[?OutputKey=='PrivateSubnetIds'].OutputValue" --output text 2>/dev/null || echo "subnet-05f97b36b136e268d,subnet-0a8f72c9f74a3a075")"
S3_BUCKET="$(aws cloudformation describe-stacks --region "$REGION" --stack-name "$WEEK1_STACK" \
  --query "Stacks[0].Outputs[?OutputKey=='ReportsBucketName'].OutputValue" --output text 2>/dev/null || echo "inv-alerts-cfn-reports-${ENV_TAG}-24110027-${ACCOUNT_ID}")"
S3_KEY="artifacts/week2/lambda_api.zip"

echo "======================================================================"
echo "  TRIỂN KHAI TUẦN 2: RDS POSTGRESQL + LAMBDA + API GATEWAY"
echo "======================================================================"
echo "Account ID      : ${ACCOUNT_ID}"
echo "Region          : ${REGION}"
echo "Stack Name      : ${STACK_NAME}"
echo "VPC ID          : ${VPC_ID}"
echo "Private Subnets : ${PRIV_SUBNETS}"
echo "S3 Artifact     : s3://${S3_BUCKET}/${S3_KEY}"
echo ""

# 1. Đóng gói Lambda + pg8000
BUILD_DIR="$(mktemp -d)"
trap 'rm -rf "$BUILD_DIR"' EXIT

echo "1) Đang cài đặt dependencies (pg8000) và đóng gói lambda_api.zip..."
pip3 install -q -r "${ROOT_DIR}/src/lambda_api/requirements.txt" -t "$BUILD_DIR"
cp "${ROOT_DIR}/src/lambda_api/handler.py" "${BUILD_DIR}/handler.py"
(cd "$BUILD_DIR" && zip -qr "${BUILD_DIR}/lambda_api.zip" .)

# 2. Upload zip lên S3 Bucket Tuần 1
echo "2) Đang upload lambda_api.zip lên S3..."
aws s3 cp "${BUILD_DIR}/lambda_api.zip" "s3://${S3_BUCKET}/${S3_KEY}" --region "$REGION"

# 3. Validate & Deploy CloudFormation
echo "3) Đang kiểm tra template CloudFormation..."
aws cloudformation validate-template \
  --region "$REGION" \
  --template-body "file://${ROOT_DIR}/infra/week2-rds-lambda-apigw.yaml" >/dev/null

echo "4) Đang triển khai CloudFormation stack '${STACK_NAME}' (mất ~5-8 phút để tạo RDS)..."
aws cloudformation deploy \
  --region "$REGION" \
  --stack-name "$STACK_NAME" \
  --template-file "${ROOT_DIR}/infra/week2-rds-lambda-apigw.yaml" \
  --parameter-overrides \
    Environment="$ENV_TAG" \
    VpcId="$VPC_ID" \
    PrivateSubnetIds="$PRIV_SUBNETS" \
    DbPassword="$DB_PASSWORD" \
    LambdaCodeS3Bucket="$S3_BUCKET" \
    LambdaCodeS3Key="$S3_KEY" \
  --tags \
    Project=InventoryStockAlerts \
    Owner=24110027 \
    Environment="$ENV_TAG" \
    Week=Week2

echo ""
echo "5) Outputs của Stack Tuần 2:"
aws cloudformation describe-stacks \
  --region "$REGION" \
  --stack-name "$STACK_NAME" \
  --query "Stacks[0].Outputs[].{Key:OutputKey,Value:OutputValue}" \
  --output table

API_URL="$(aws cloudformation describe-stacks --region "$REGION" --stack-name "$STACK_NAME" \
  --query "Stacks[0].Outputs[?OutputKey=='ApiEndpointUrl'].OutputValue" --output text)"
echo ""
echo "Hoàn tất! Chạy kiểm thử API bằng lệnh:"
echo "  API_URL=\"${API_URL}\" ./scripts/05-test-week2-api.sh"
