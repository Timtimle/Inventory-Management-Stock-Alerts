# Kết quả tuần 3 — Nguyễn Gia Bảo (24110008)

AWS Academy Learner Lab · account `459503953615` · Region `us-east-1` · ngày 23/12/2026, UTC+7.

| Kiểm thử | Kết quả quan sát |
|---|---|
| Unit tests cục bộ | 6/6 đạt bằng Python 3.11. Lambda trên AWS dùng Python 3.12 |
| CloudFormation | Validate báo Valid. Stack `inventory-reports-24110008-dev` và 10 tài nguyên hiển thị CREATE_COMPLETE |
| Lambda thủ công | 21:27:47, request `728744fc-8423-4e38-949c-1ccdc0b75522`, nguồn `manual`, trả về bốn hàng và hai khóa S3 |
| PDF/CSV tải từ S3 | Cả hai tệp tải thành công. Đối chiếu bốn hàng và năm trường bằng Python từ CSV và luồng văn bản PDF. PDF có bảng xref hợp lệ |
| EventBridge | Rule `inventory-reports-24110008-dev` chạy theo lịch 1 phút. CloudWatch Logs ghi `source=aws.events` lúc 21:28:59 (event `18639707-a5d0-03c6-8cb9-54ae1a259e59`, request `f1ee0048-464f-4326-855a-028d0f19d66d`) và 21:29:59 (event `fdfa43de-771e-dd0f-3317-8664c0ee1a92`, request `0c383daa-67d9-4b27-bde2-a89db23521ee`). Các log đều ghi khóa PDF/CSV. Đã xác minh rule trở về Disabled |
| Bảo mật S3 | Bucket trong us-east-1, Versioning Enabled, Block all public access On, mã hóa mặc định SSE-S3 và policy từ chối truyền tải thiếu HTTPS |
| CloudWatch Dashboard | Có Invocations, Errors, Throttles, Duration và Error Rate |
| Lỗi có kiểm soát | `{"force_error":true}` trả RuntimeError đúng thiết kế, request `81d8c5e7-0056-451d-9847-e922d00c6882` |
| Alarm History và SNS | Errors chuyển OK → ALARM lúc 21:32:10. History ghi Successfully executed action tới SNS topic tuần 2. Topic có một email Confirmed. Hộp thư sinh viên nhận thư AWS Notifications về đúng alarm lúc 21:32 |
| Phục hồi | Lần gọi `{}` tạo hai tệp và trả bốn hàng, request `34866b83-44e6-4f65-a7c8-9bd756b2e009`. Errors trở về OK lúc 21:33:10 |
| Chi phí | Console Home hiển thị 0,00 USD chi phí tháng hiện tại trước triển khai. Chưa xác minh chi phí sau kiểm thử |
| Minh chứng | 0 ảnh toàn màn hình hợp lệ. Windows chặn chuyển tab khi phát hiện thao tác của người dùng trên Chrome. Console và email đã xác minh trực tiếp |

| SKU | Tên sản phẩm | Tồn | Ngưỡng | Trạng thái |
|---|---|---:|---:|---|
| SKU001 | USB-C Cable | 3 | 5 | LOW_STOCK |
| SKU002 | Laptop Stand | 18 | 5 | IN_STOCK |
| SKU003 | Wireless Mouse | 0 | 4 | OUT_OF_STOCK |
| SKU004 | HDMI Adapter | 5 | 5 | IN_STOCK |

## Trạng thái tài nguyên

| Tài nguyên | Trạng thái |
|---|---|
| Stack dev | CREATE_COMPLETE, giữ để chụp minh chứng |
| EventBridge | Disabled sau lượt test |
| Lambda, quyền gọi, CloudWatch log group | Còn trong stack dev |
| S3 bucket và bucket policy | Còn trong stack dev, giữ hai định dạng báo cáo |
| CloudWatch Dashboard và ba alarms | Còn trong stack dev, Errors đã về OK |
| SNS tuần 2 | Topic và subscription dùng lại vẫn hoạt động |
| Tệp template staging | Còn trong bucket staging CloudFormation có sẵn |

Chưa xóa tài nguyên demo vì chưa đủ ảnh. Không triển khai prod hay tạo RDS. [Kế hoạch và bàn giao PostgreSQL](../../docs/plan-week3.md).
