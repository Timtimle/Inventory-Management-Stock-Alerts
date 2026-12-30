# Demo backend tuần 4

**Tài khoản Learner Lab** `595433644752` · **Region** `us-east-1` · **Nhánh** `week4`

1. Mở RDS và cho thấy `inv-alerts-dev-pg` dùng PostgreSQL, subnet private và mã hóa. Nếu đã dừng, khởi động trước buổi demo và chờ `available`.
2. Lấy `ApiEndpointUrl` từ stack `inv-alerts-week2-24110027`. Gọi `GET /health` không ký nhận 403. Khi ký SigV4 bằng quyền Learner Lab, phản hồi 200 và hiển thị TLS đang hoạt động, đã xác minh CA.
3. Dùng `scripts/09-week4-e2e-perf-24110027.py` để tạo SKU demo tồn 10, nhập 5, xuất 12 còn 3. Lệnh xuất 50 nhận 400. Màn hình tồn vẫn là 3 và lịch sử có 3 bản ghi.
4. Mở hai object PDF và CSV do Lambda báo cáo tạo trên S3. Chỉ ra SKU mới có số lượng 3, ngưỡng 5, trạng thái `LOW_STOCK` trong CSV. Giải thích cả hai định dạng dùng cùng nguồn RDS.
5. Trình bày kết quả benchmark 20 request với 4 luồng và trạng thái HTTP, p50, p95. Trình bày hai mốc khôi phục nếu có, gồm thời gian RDS đạt `available` và thời gian dữ liệu được xác minh. Dùng kết quả đã ghi để tránh tạo thêm RDS chỉ để trình chiếu.
6. Kết thúc demo, xác nhận lịch báo cáo ở `DISABLED`, dừng RDS chính và giữ snapshot nguồn.

## Chạy lại phần tích hợp

```bash
export AWS_REGION=us-east-1
aws sts get-caller-identity --query Account --output text
export API_URL="$(aws cloudformation describe-stacks --stack-name inv-alerts-week2-24110027 --query "Stacks[0].Outputs[?OutputKey=='ApiEndpointUrl'].OutputValue" --output text)"
export REPORT_FN=inventory-reports-rds-24110027-dev
python3 scripts/09-week4-e2e-perf-24110027.py
```

Kịch bản tạo thêm một SKU demo mỗi lần chạy. Chỉ chạy trong môi trường đồ án. File `scripts/10-week4-restore-cleanup-24110027.sh` dành cho diễn tập restore, và `scripts/11-week4-verify-restore-24110027.py` chỉ đối chiếu dữ liệu trên bản restore đã tạo.
