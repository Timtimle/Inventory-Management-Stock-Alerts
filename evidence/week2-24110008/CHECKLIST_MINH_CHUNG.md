# Minh chứng tuần 2 – Nguyễn Gia Bảo (24110008)

Lưu ảnh thật từ AWS Learner Lab; trong từng ảnh nên thấy Account ID, Region (us-east-1), thời gian. **Không đưa mật khẩu/secret lên GitHub.**

- [ ] `01-cloudformation-alerts.png` – Stack EventBridge/Lambda/SNS ở trạng thái CREATE_COMPLETE hoặc UPDATE_COMPLETE và Outputs.
- [ ] `02-eventbridge-rule.png` – Rule được bật, Target là Lambda `inv-alerts-dev-low-stock`.
- [ ] `03-alert-lambda.png` – Lambda, Role/VPC/Region, **không mở phần environment variables chứa DB_PASSWORD**.
- [ ] `04-sns-topic-confirmed.png` – SNS Topic và email subscription `Confirmed`.
- [ ] `05-lambda-test.png` – Test Lambda `{"dry_run": true}` và test gửi cảnh báo sau khi có sản phẩm tồn thấp.
- [ ] `06-received-sns-email.png` – Email cảnh báo nhận thật (che thông tin cá nhân nếu cần).
- [ ] `07-cloudwatch-logs.png` – Log CloudWatch của Lambda cho lần chạy thực tế.
- [ ] `08-local-unit-tests.png` – Terminal chạy `python -m unittest discover -s tests -p test_week2_alerts.py -v`.

**Lưu ý:** Hạ tầng triển khai trên tài khoản của Khoa thì ảnh thể hiện Account ID của Khoa; không ghi thành ảnh của tài khoản Bảo. Bảo nên tự thao tác, chụp ảnh màn hình và ghi vai trò của mình trong worklog. Nếu deploy trên tài khoản của Bảo, phải xây dựng hạ tầng tương ứng và chỉnh các tham số; không sử dụng ID VPC/RDS của tài khoản Khoa.

**Trạng thái:** Checklist chuẩn bị, chưa xác nhận đã có ảnh hoặc kết quả triển khai.
