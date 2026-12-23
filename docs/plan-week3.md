# Kế hoạch tuần 3 — Inventory Management System with Stock Alerts

Nhánh `week3`. Môi trường demo dev của Nguyễn Gia Bảo (24110008) dùng AWS Academy Learner Lab, tài khoản `459503953615`, Region `us-east-1`.

| Hạng mục | Nguyễn Gia Bảo | Mai Anh Khoa | Tiêu chí nghiệm thu |
|---|---|---|---|
| Integration · 3 giờ | Lambda Python 3.12 tạo PDF/CSV từ dữ liệu mẫu, lưu S3 | Tích hợp nguồn PostgreSQL trên tài khoản riêng | Đối chiếu năm trường báo cáo với bốn SKU mẫu. Kiểm tra gọi thủ công và theo lịch |
| Security | Kiểm tra Versioning, Block Public Access, SSE-S3 và HTTPS của bucket dev | Dùng kết nối RDS riêng và quyền SQL chỉ đọc | Đối chiếu quyền LabRole, ARN EventBridge và các thiết lập S3 |
| Monitoring · 3 giờ | Dashboard, alarms, SNS và lỗi có kiểm soát | Phối hợp xác minh lỗi nguồn RDS trong môi trường của Khoa | Có log, alarm history, SNS action và email thực nhận. Sau đó xác minh hệ thống phục hồi |
| Automation/IaC · 2 giờ | CloudFormation, cấu hình dev/prod, unit tests và dọn demo dev | Quản lý IaC mạng/backend theo phần đã phân công | Tái triển khai từ template, lưu checklist và dọn riêng tài nguyên demo |

Tổng phân công của Bảo là 8 giờ. Security nằm trong các khối Integration và Automation/IaC. Dùng [checklist chung](../evidence/week3-24110008/CHECKLIST_MINH_CHUNG.md) khi chạy nghiệm thu.

## Triển khai lại và nghiệm thu

1. Kiểm tra account, Region, LabRole và SNS subscription hiện có. Dùng `infra/week3-reports-24110008.yaml` cho stack dev riêng. Cập nhật khối `ZipFile` cùng lúc nếu sửa handler. Chạy `python -m unittest discover -s tests -p test_week3_reports.py -v`.
2. Giữ `ScheduleState=DISABLED` lúc tạo stack. Điền `ExistingTopicArn` cho SNS standard cùng account/Region có email Confirmed. Nếu dùng topic mới, dùng tham số `AlertEmail` và xác nhận đăng ký trước bài test cảnh báo. Template mặc định chạy hàng ngày lúc 00:00 UTC khi bật lịch.
3. Gọi Test với `{}`, tải hai tệp từ S3 và đối chiếu nội dung. Bật rule dev với `rate(1 minute)` trong cửa sổ test. Đối chiếu `source=aws.events`, event ID, request ID và cặp key trong CloudWatch Logs. Tắt rule sau khi thấy lượt chạy lịch.
4. Khi rule đã tắt, gửi `{"force_error":true}` một lần cho Lambda dev. Kiểm tra Errors chuyển ALARM, History ghi SNS action và email thực nhận. Gọi lại `{}` và xác minh khôi phục.
5. Sau khi có đủ minh chứng, kiểm tra riêng bucket kết quả của stack dev rồi xóa object versions và delete markers để CloudFormation xóa được bucket. Xóa stack demo, xác minh từng tài nguyên và ghi chi phí nếu có dữ liệu. Giữ SNS topic tuần 2 và bucket staging CloudFormation dùng chung.

## Bàn giao nguồn PostgreSQL cho Khoa

Trong nhánh/phần công việc của Khoa, thay `load_inventory()` trong `src/lambda_report/handler.py` bằng adapter dùng cách kết nối đang có ở backend. Mỗi hàng trả về là `(sku, name, quantity, threshold)` với số lượng và ngưỡng là số nguyên không âm. Giữ renderer và hợp đồng S3.

```sql
SELECT p.sku, p.name, COALESCE(i.quantity_on_hand, 0), p.reorder_threshold
FROM products AS p
LEFT JOIN inventory AS i ON i.product_id = p.id
ORDER BY p.sku;
```

Dùng Lambda trong VPC riêng của Khoa và cấu hình security group RDS chỉ nhận PostgreSQL 5432 từ security group của Lambda. Đóng gói driver tương thích Python 3.12 và kiến trúc Lambda, dùng tài khoản DB chỉ đọc và tham chiếu bí mật trong môi trường AWS của Khoa. Bảo đảm Lambda có đường tới S3 qua cấu hình mạng của Khoa, chẳng hạn S3 gateway endpoint. Giữ log ở mức số hàng và khóa báo cáo. PDF dùng Courier và bỏ dấu tiếng Việt. CSV giữ Unicode. Nếu cần PDF giữ nguyên Unicode, đóng gói font Unicode cùng renderer trong bản triển khai RDS.
