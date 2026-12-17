#!/usr/bin/env bash
set -euo pipefail
REGION="${AWS_REGION:-us-east-1}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
: "${DB_PASSWORD:?Set DB_PASSWORD to the existing Week 2 RDS password}"
: "${ALERT_EMAIL:?Set ALERT_EMAIL to the inbox that will confirm SNS}"
get_output() {
 aws cloudformation describe-stacks --region "$REGION" --stack-name "$1" \
  --query "Stacks[0].Outputs[?OutputKey=='$2'].OutputValue" --output text
}
FOUNDATION="inv-alerts-week1-24110027"
BACKEND="inv-alerts-week2-24110027"
ALERTS="inv-alerts-week2-alerts-24110008"
STATE="$(aws cloudformation describe-stacks --region "$REGION" --stack-name "$BACKEND" --query "Stacks[0].StackStatus" --output text)"
[[ "$STATE" == "CREATE_COMPLETE" || "$STATE" == "UPDATE_COMPLETE" ]] || { echo "Deploy backend/RDS stack first"; exit 1; }
VPC="$(get_output "$FOUNDATION" VpcId)"
SUBNETS="$(get_output "$FOUNDATION" PrivateSubnetIds)"
BUCKET="$(get_output "$FOUNDATION" ReportsBucketName)"
SG="$(get_output "$BACKEND" LambdaSecurityGroupId)"
ENDPOINT="$(get_output "$BACKEND" RdsEndpoint)"
for value in "$VPC" "$SUBNETS" "$BUCKET" "$SG" "$ENDPOINT"; do
 [[ -n "$value" && "$value" != None ]] || { echo "Missing stack output"; exit 1; }
done
BUILD="$(mktemp -d)"
trap 'rm -rf "$BUILD"' EXIT
python3 -m pip install --quiet -r "$ROOT/src/lambda_alert/requirements.txt" -t "$BUILD"
cp "$ROOT/src/lambda_alert/handler.py" "$BUILD/handler.py"
curl -fsSL https://truststore.pki.rds.amazonaws.com/global/global-bundle.pem -o "$BUILD/global-bundle.pem"
(cd "$BUILD" && zip -qr "/tmp/stock-alert-24110008.zip" .)
aws s3 cp "/tmp/stock-alert-24110008.zip" "s3://$BUCKET/artifacts/week2/stock-alert.zip" --region "$REGION"
rm -f "/tmp/stock-alert-24110008.zip"
aws cloudformation validate-template --region "$REGION" --template-body "file://$ROOT/infra/week2-alerts.yaml" >/dev/null
aws cloudformation deploy --region "$REGION" --stack-name "$ALERTS" \
 --template-file "$ROOT/infra/week2-alerts.yaml" \
 --parameter-overrides "VpcId=$VPC" "PrivateSubnetIds=$SUBNETS" \
 "LambdaSecurityGroupId=$SG" "RdsEndpoint=$ENDPOINT" \
 "DbPassword=$DB_PASSWORD" "ArtifactBucket=$BUCKET" "NotificationEmail=$ALERT_EMAIL" \
 --tags Project=InventoryStockAlerts Owner=24110008 Environment=dev Week=Week2
aws cloudformation describe-stacks --region "$REGION" --stack-name "$ALERTS" --query 'Stacks[0].Outputs' --output table
echo "Confirm the SNS email subscription before testing notifications."
echo "The SNS interface endpoint incurs hourly charges while running."
