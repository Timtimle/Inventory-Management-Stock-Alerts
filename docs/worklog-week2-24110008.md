# Worklog tuần 2 – Nguyễn Gia Bảo (24110008)

Inventory Management System with Stock Alerts · nhánh `week2`

## Ngày 17/12/2026, giờ Việt Nam (UTC+7)

Phiên có Codex hỗ trợ từ 15:15:50 đến 15:33:08, khoảng 17 phút tính đến lúc kiểm tra ảnh. Không cộng thời gian chưa xác minh của các lần soạn mã trước.

| Thời điểm | Công việc và kết quả |
| --- | --- |
| 15:15–15:20 | Xác minh phiên voclabs của 24110008, tài khoản 459503953615, us-east-1. LabRole có VocLabPolicy1–3. Không được phép gọi `access-analyzer:ListPolicyGenerations`. |
| 15:20–15:25 | Chạy kiểm thử cục bộ. Tạo stack `inventory-low-stock-24110008` lúc 15:24:50 bằng [template demo](../infra/week2-demo-24110008.yaml), để trống Email. Không sử dụng RDS, VPC hay endpoint. |
| 15:25–15:29 | Kiểm tra SNS Standard và Lambda Python 3.12 dùng LabRole. Gọi Test đồng bộ lúc 15:28:54. Lambda gửi SKU001, tồn 3 dưới ngưỡng 5. SNS trả MessageId. |
| 15:29–15:33 | Đối chiếu CloudWatch, kiểm tra target Lambda của rule một phút, xác nhận Disabled và lưu [ảnh gốc](../evidence/week2-24110008/). |

## Kết quả và giới hạn

- `python -B -m unittest discover -s tests -p test_demo_24110008.py` đạt 3/3 với AWS SDK giả lập, gồm gọi thủ công, sự kiện theo lịch và lỗi publish.
- Lần gọi thật có nguồn `manual`, RequestId `529a8ce8-8959-420a-99a5-5c36fa72890c`, SNS MessageId `effddf9f-7f90-50da-a50b-bc02e018e2d9`. Đã đối chiếu ở `/aws/lambda/inventory-low-stock-24110008`.
- Topic chưa có subscription. Chưa gửi email đến hộp thư. Rule có target nhưng chưa được cấp quyền invoke và chưa chạy theo lịch.
- Khi cập nhật stack với Email, điều kiện Connect tạo subscription và quyền invoke giới hạn theo ARN rule. Sau khi xác nhận email, bật rule để kiểm thử. Lambda gọi DisableRule trước khi publish đối với nguồn `aws.events`. Cần kiểm tra trạng thái Disabled, log theo lịch và email thực nhận.
- Mã tích hợp PostgreSQL có sẵn được giữ nguyên. Không sử dụng template `week2-alerts.yaml` cho phiên demo này.
