#!/usr/bin/env bash
# ==============================================================================
# Script 05: Kiểm thử API Gateway -> Lambda -> RDS PostgreSQL (Tuần 2)
# Đề tài : Inventory management system with stock alerts
# SV     : Mai Anh Khoa (MSSV: 24110027) - Tuần 2
# Cách chạy:
#   API_URL="https://xxxxxxxxxx.execute-api.us-east-1.amazonaws.com" ./scripts/05-test-week2-api.sh
# ==============================================================================
set -euo pipefail

API_URL="${API_URL:-}"
if [[ -z "$API_URL" ]]; then
  echo "[LỖI] Vui lòng truyền biến API_URL (lấy từ Output ApiEndpointUrl của Stack Tuần 2)."
  exit 1
fi
API_URL="${API_URL%/}"

echo "======================================================================"
echo "  KIỂM THỬ END-TO-END API GATEWAY -> LAMBDA -> RDS POSTGRESQL"
echo "  API_URL: ${API_URL}"
echo "======================================================================"

echo -e "\n1) GET /health (Kiểm tra kết nối RDS):"
curl -sS -w "\nHTTP %{http_code}\n" "${API_URL}/health"

echo -e "\n2) POST /admin/init-db (Khởi tạo bảng PostgreSQL từ schema.sql):"
curl -sS -X POST -w "\nHTTP %{http_code}\n" "${API_URL}/admin/init-db"

SKU="SKU-TEST-$(date +%s)"
echo -e "\n3) POST /products (Tạo sản phẩm mới ${SKU}, tồn đầu 20, ngưỡng 5):"
PROD_RESP="$(curl -sS -X POST "${API_URL}/products" \
  -H "Content-Type: application/json" \
  -d "{\"sku\":\"${SKU}\",\"name\":\"Wireless Mouse\",\"unit\":\"pcs\",\"reorder_threshold\":5,\"initial_quantity\":20}")"
echo "$PROD_RESP"

PROD_ID="$(echo "$PROD_RESP" | python3 -c "import sys, json; print(json.load(sys.stdin)['product']['id'])")"
echo "-> Created product_id = ${PROD_ID}"

echo -e "\n4) POST /stock/in (+10 -> kỳ vọng 30):"
curl -sS -X POST -w "\nHTTP %{http_code}\n" "${API_URL}/stock/in" \
  -H "Content-Type: application/json" \
  -d "{\"product_id\":${PROD_ID},\"quantity\":10,\"note\":\"Restock batch 1\"}"

echo -e "\n5) POST /stock/out (-26 -> kỳ vọng 4, thấp hơn ngưỡng 5):"
curl -sS -X POST -w "\nHTTP %{http_code}\n" "${API_URL}/stock/out" \
  -H "Content-Type: application/json" \
  -d "{\"product_id\":${PROD_ID},\"quantity\":26,\"note\":\"Customer order\"}"

echo -e "\n6) POST /stock/out (-100 vượt tồn -> kỳ vọng HTTP 400 & ROLLBACK):"
curl -sS -X POST -w "\nHTTP %{http_code}\n" "${API_URL}/stock/out" \
  -H "Content-Type: application/json" \
  -d "{\"product_id\":${PROD_ID},\"quantity\":100,\"note\":\"Over-stock test\"}"

echo -e "\n7) GET /inventory (Xem tồn kho hiện tại, xác nhận vẫn còn 4):"
curl -sS -w "\nHTTP %{http_code}\n" "${API_URL}/inventory"

echo -e "\n8) GET /movements?product_id=${PROD_ID} (Lịch sử nhập/xuất):"
curl -sS -w "\nHTTP %{http_code}\n" "${API_URL}/movements?product_id=${PROD_ID}"

echo -e "\n======================================================================"
echo "  HOÀN TẤT KIỂM THỬ TUẦN 2!"
echo "======================================================================"
