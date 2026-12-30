#!/usr/bin/env bash
# ==============================================================================
# Script 10: Tuần 4 — Kiểm thử E2E/Hiệu năng, Diễn tập khôi phục Snapshot & Dọn RDS
# Đề tài : Inventory Management System with Stock Alerts
# SV     : Mai Anh Khoa (MSSV: 24110027)
# ==============================================================================
set -euo pipefail

REGION="${AWS_REGION:-us-east-1}"
EXPECTED_ACCOUNT="${EXPECTED_ACCOUNT:-595433644752}"
WEEK2_STACK="${WEEK2_STACK:-inv-alerts-week2-24110027}"
WEEK3_STACK="${WEEK3_STACK:-inv-alerts-week3-reports-24110027}"
DB_ID="${DB_ID:-inv-alerts-dev-pg}"
SNAPSHOT_ID="${SNAPSHOT_ID:-inv-alerts-week3-24110027-snap}"
RESTORE_DB_ID="${RESTORE_DB_ID:-inv-alerts-w4-restore-24110027}"
export AWS_DEFAULT_REGION="$REGION" AWS_PAGER=""

ACCOUNT_ID="$(aws sts get-caller-identity --query 'Account' --output text)"
if [[ "$ACCOUNT_ID" != "$EXPECTED_ACCOUNT" ]]; then
  echo "[LỖI] Sai AWS Account! Hiện tại=${ACCOUNT_ID}, kỳ vọng=${EXPECTED_ACCOUNT}"
  exit 1
fi

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
get_output() {
  aws cloudformation describe-stacks --region "$REGION" --stack-name "$1" \
    --query "Stacks[0].Outputs[?OutputKey=='$2'].OutputValue" --output text
}

API_URL="$(get_output "$WEEK2_STACK" ApiEndpointUrl)"
RDS_SG="$(get_output "$WEEK2_STACK" RdsSecurityGroupId)"
REPORT_FN="$(get_output "$WEEK3_STACK" ReportFunctionName)"
SUBNET_GROUP="$(aws rds describe-db-instances --region "$REGION" --db-instance-identifier "$DB_ID" \
  --query 'DBInstances[0].DBSubnetGroup.DBSubnetGroupName' --output text)"
PARAMETER_GROUP="$(aws rds describe-db-instances --db-instance-identifier "$DB_ID" \
  --query 'DBInstances[0].DBParameterGroups[0].DBParameterGroupName' --output text)"

[[ "$RESTORE_DB_ID" != "$DB_ID" && "$RESTORE_DB_ID" == inv-alerts-w4-restore-24110027* ]] || exit 1
[[ "$(aws rds describe-db-snapshots --db-snapshot-identifier "$SNAPSHOT_ID" \
  --query 'DBSnapshots[0].DBInstanceIdentifier' --output text)" == "$DB_ID" ]] || exit 1

echo "======================================================================"
echo "  TUẦN 4 (24110027) — ACCOUNT ${ACCOUNT_ID} (${REGION})"
echo "======================================================================"

echo "1) Khởi động RDS chính '${DB_ID}' nếu đang stopped..."
STATUS="$(aws rds describe-db-instances --region "$REGION" --db-instance-identifier "$DB_ID" \
  --query 'DBInstances[0].DBInstanceStatus' --output text)"
echo "   -> Trạng thái hiện tại: ${STATUS}"
if [[ "$STATUS" == "stopped" ]]; then
  aws rds start-db-instance --region "$REGION" --db-instance-identifier "$DB_ID" >/dev/null
fi
if [[ "$STATUS" != "available" ]]; then
  aws rds wait db-instance-available --region "$REGION" --db-instance-identifier "$DB_ID"
fi

echo "2) Chạy kiểm thử E2E + Báo cáo tích hợp + Hiệu năng API..."
API_URL="$API_URL" REPORT_FN="$REPORT_FN" AWS_REGION="$REGION" \
  python3 "${ROOT_DIR}/scripts/09-week4-e2e-perf-24110027.py"

echo "3) Diễn tập khôi phục từ Snapshot '${SNAPSHOT_ID}' -> '${RESTORE_DB_ID}'..."
T_START="$(date +%s)"
aws rds restore-db-instance-from-db-snapshot \
  --region "$REGION" \
  --db-instance-identifier "$RESTORE_DB_ID" \
  --db-snapshot-identifier "$SNAPSHOT_ID" \
  --db-instance-class db.t3.micro \
  --db-subnet-group-name "$SUBNET_GROUP" \
  --db-parameter-group-name "$PARAMETER_GROUP" \
  --vpc-security-group-ids "$RDS_SG" \
  --no-publicly-accessible \
  --no-multi-az \
  --tags Key=Project,Value=InventoryStockAlerts Key=Owner,Value=24110027 Key=Week,Value=Week4 >/dev/null

aws rds wait db-instance-available --region "$REGION" --db-instance-identifier "$RESTORE_DB_ID"
T_END="$(date +%s)"
echo "   -> Restore đến available: $((T_END - T_START)) giây"

aws rds describe-db-instances --region "$REGION" --db-instance-identifier "$RESTORE_DB_ID" \
  --query 'DBInstances[0].{Id:DBInstanceIdentifier,Status:DBInstanceStatus,Engine:EngineVersion,Class:DBInstanceClass,Public:PubliclyAccessible,Encrypted:StorageEncrypted,Endpoint:Endpoint.Address}' \
  --output table

echo "4) Kiểm tra dữ liệu khôi phục qua TLS..."
RESTORE_DB_ID="$RESTORE_DB_ID" REPORT_FN="$REPORT_FN" AWS_REGION="$REGION" \
  python3 "${ROOT_DIR}/scripts/11-week4-verify-restore-24110027.py"
echo "   -> Restore đến khi dữ liệu được xác minh: $(($(date +%s) - T_START)) giây"

if [[ "${CLEANUP_AFTER_VERIFY:-0}" != "1" ]]; then
  echo "Hoàn tất đối chiếu. Bản restore và RDS chính vẫn tồn tại để kiểm tra."
  echo "Chỉ dọn bản restore sau khi xác minh ID và giữ snapshot nguồn."
  exit 0
fi
echo "   -> Xóa bản restore tạm đã tạo trong lần chạy này..."
aws rds delete-db-instance \
  --region "$REGION" \
  --db-instance-identifier "$RESTORE_DB_ID" \
  --skip-final-snapshot >/dev/null
aws rds wait db-instance-deleted --region "$REGION" --db-instance-identifier "$RESTORE_DB_ID"
echo "   -> Đã xóa xong '${RESTORE_DB_ID}'."

echo "5) Kiểm tra trạng thái EventBridge & VPC Endpoints tối ưu chi phí..."
aws events list-rules --region "$REGION" --query 'Rules[].[Name,State]' --output table
aws ec2 describe-vpc-endpoints --region "$REGION" --query 'VpcEndpoints[].[VpcEndpointId,VpcEndpointType,ServiceName,State]' --output table

echo "6) Dừng RDS chính '${DB_ID}' để tiết kiệm chi phí Learner Lab..."
aws rds stop-db-instance --region "$REGION" --db-instance-identifier "$DB_ID" >/dev/null
aws rds describe-db-instances --region "$REGION" --db-instance-identifier "$DB_ID" \
  --query 'DBInstances[0].{Id:DBInstanceIdentifier,Status:DBInstanceStatus}' --output table
echo "Hoàn tất kịch bản Tuần 4!"
