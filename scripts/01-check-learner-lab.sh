#!/usr/bin/env bash
# ==============================================================================
# Script 01: Kiểm tra môi trường AWS Academy Learner Lab, Region và LabRole
# Đề tài : Inventory management system with stock alerts
# SV     : Mai Anh Khoa (MSSV: 24110027) - Tuần 1
# Cách chạy (trên AWS CloudShell hoặc Git Bash đã cấu hình AWS CLI):
#   chmod +x scripts/01-check-learner-lab.sh
#   ./scripts/01-check-learner-lab.sh
# ==============================================================================
set -euo pipefail

ALLOWED_REGIONS=("us-east-1" "us-west-2")
TARGET_REGION="${AWS_REGION:-${AWS_DEFAULT_REGION:-us-east-1}}"

echo "======================================================================"
echo "  KIỂM TRA MÔI TRƯỜNG AWS LEARNER LAB - SV: 24110027 (WEEK 1)"
echo "======================================================================"
echo "[Thời gian UTC]      : $(date -u '+%Y-%m-%d %H:%M:%S UTC')"
echo "[Thời gian VN (+7)]  : $(TZ='Asia/Ho_Chi_Minh' date '+%Y-%m-%d %H:%M:%S +07' 2>/dev/null || date)"
echo ""

echo "1) Kiểm tra phiên bản AWS CLI:"
aws --version
echo ""

echo "2) Kiểm tra danh tính tài khoản hiện tại (Account ID & Caller ARN):"
CALLER_JSON="$(aws sts get-caller-identity --output json)"
ACCOUNT_ID="$(echo "$CALLER_JSON" | grep -oE '"Account":[[:space:]]*"[0-9]+"' | grep -oE '[0-9]+')"
CALLER_ARN="$(echo "$CALLER_JSON" | grep -oE '"Arn":[[:space:]]*"[^"]+"' | cut -d'"' -f4)"
echo "   - Account ID : $ACCOUNT_ID"
echo "   - Caller ARN : $CALLER_ARN"
echo ""

echo "3) Kiểm tra Region hiện tại (quy định chỉ dùng us-east-1 hoặc us-west-2):"
echo "   - Region đang chọn: $TARGET_REGION"
REGION_VALID="false"
for r in "${ALLOWED_REGIONS[@]}"; do
  if [[ "$TARGET_REGION" == "$r" ]]; then
    REGION_VALID="true"
  fi
done
if [[ "$REGION_VALID" != "true" ]]; then
  echo "   [LỖI] Region '$TARGET_REGION' KHÔNG hợp lệ! Hãy chạy: export AWS_REGION=us-east-1"
  exit 1
fi
echo "   [OK] Region hợp lệ theo yêu cầu đề tài."
echo ""

echo "4) Kiểm tra Availability Zones khả dụng tại $TARGET_REGION:"
aws ec2 describe-availability-zones \
  --region "$TARGET_REGION" \
  --filters "Name=state,Values=available" \
  --query "AvailabilityZones[].{ZoneName:ZoneName,ZoneId:ZoneId,State:State}" \
  --output table
echo ""

echo "5) Kiểm tra LabRole (quy định dùng LabRole có sẵn, không tạo IAM User/Role):"
if aws iam get-role --role-name LabRole --query "Role.{RoleName:RoleName,Arn:Arn,CreateDate:CreateDate}" --output table 2>/dev/null; then
  echo "   [OK] Đã tìm thấy LabRole."
else
  echo "   [CẢNH BÁO] Không đọc được trực tiếp iam:GetRole (một số Learner Lab giới hạn quyền đọc IAM)."
  echo "   -> ARN mặc định của LabRole là: arn:aws:iam::${ACCOUNT_ID}:role/LabRole"
fi
echo ""

echo "6) Kiểm tra LabInstanceProfile:"
if aws iam get-instance-profile --instance-profile-name LabInstanceProfile --query "InstanceProfile.{Name:InstanceProfileName,Arn:Arn}" --output table 2>/dev/null; then
  echo "   [OK] Đã tìm thấy LabInstanceProfile."
else
  echo "   [CẢNH BÁO] Không đọc được trực tiếp iam:GetInstanceProfile."
  echo "   -> ARN mặc định là: arn:aws:iam::${ACCOUNT_ID}:instance-profile/LabInstanceProfile"
fi
echo ""

echo "7) Kiểm tra tài nguyên VPC và S3 hiện có trong tài khoản:"
aws ec2 describe-vpcs \
  --region "$TARGET_REGION" \
  --query "Vpcs[].{VpcId:VpcId,Cidr:CidrBlock,IsDefault:IsDefault,Name:Tags[?Key=='Name']|[0].Value}" \
  --output table

aws s3 ls || true
echo ""
echo "======================================================================"
echo "  HOÀN TẤT KIỂM TRA! (Chụp ảnh màn hình terminal này làm minh chứng)"
echo "======================================================================"
