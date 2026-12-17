# Worklog tuần 2 – Nguyễn Gia Bảo (24110008)

**Đề tài:** Inventory Management System with Stock Alerts  
**Giai đoạn:** 11–18/12/2026  
**Git branch:** `week2`

| Nội dung | Tài liệu / mã nguồn | Thời gian thực tế | Trạng thái |
| --- | --- | --- | --- |
| Xây dựng luồng EventBridge → Lambda → RDS → SNS | `src/lambda_alert/handler.py`, `infra/week2-alerts.yaml` | Chưa xác nhận | Có mã nguồn |
| Thiết kế lọc tồn thấp và tránh gửi lặp | `src/lambda_alert/handler.py` | Chưa xác nhận | Có mã nguồn |
| Chuẩn bị triển khai và kiểm thử | `scripts/06-deploy-week2-alerts.sh`, `tests/test_week2_alerts.py` | Chưa xác nhận | Có mã nguồn, chưa xác nhận chạy AWS |
| Kiểm thử trên AWS, ảnh Console và email SNS | `evidence/week2-24110008/` | Chưa xác nhận | Chưa có minh chứng |

**Trạng thái thực tế:** Đã đưa mã nguồn lên nhánh `week2`; còn cần chạy unit tests, triển khai trên AWS Learner Lab và lưu ảnh thực tế.

**AI hỗ trợ:** ChatGPT (GPT-6) hỗ trợ tạo mã mẫu, template CloudFormation, kiểm thử và tài liệu. Kết quả AWS và giờ làm thực tế chỉ cập nhật sau khi xác minh.
