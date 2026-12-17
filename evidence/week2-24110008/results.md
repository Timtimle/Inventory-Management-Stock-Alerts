# Kiểm thử cảnh báo tồn kho ngày 17/12/2026

Tài khoản 459503953615, us-east-1. Stack, rule, Lambda và topic cùng tên `inventory-low-stock-24110008`. Dữ liệu mẫu SKU001 có tồn kho 3, ngưỡng 5. Giờ Việt Nam (UTC+7).

| Lần gọi | RequestId Lambda | MessageId SNS | Kết quả |
|---|---|---|---|
| 15:28:54 · manual | `529a8ce8-8959-420a-99a5-5c36fa72890c` | `effddf9f-7f90-50da-a50b-bc02e018e2d9` | Publish thành công khi chưa có người nhận |
| 18:10:00 · aws.events | `1a51c2f6-1967-45fc-a9e8-db216f7e2fa1` | `22740b2f-b68d-5bbb-a340-68b273c6f2cb` | Publish lúc 18:10:03. Gmail nhận lúc 18:10 |

Đối chiếu [email](06-sns-email.png) với [CloudWatch](07-cloudwatch-logs.png) theo RequestId, nguồn, SKU, số lượng và ngưỡng. Đã xác nhận [quyền invoke](08-lambda-permission.png) theo ARN rule trước khi [bật lịch](10-rule-enabled.png). Lambda gọi DisableRule trước khi gửi SNS. Kiểm tra lại lúc 18:10:14 thấy [Disabled](04-eventbridge-rule.png). Không bật lại sau kiểm thử.
