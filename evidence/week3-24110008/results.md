# Kết quả tuần 3 — Nguyễn Gia Bảo (24110008)

## Lượt kiểm thử đầu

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
| Minh chứng | Hai báo cáo mẫu tải từ S3 trong lượt đầu. Xem [checklist](CHECKLIST_MINH_CHUNG.md) |

| SKU | Tên sản phẩm | Tồn | Ngưỡng | Trạng thái |
|---|---|---:|---:|---|
| SKU001 | USB-C Cable | 3 | 5 | LOW_STOCK |
| SKU002 | Laptop Stand | 18 | 5 | IN_STOCK |
| SKU003 | Wireless Mouse | 0 | 4 | OUT_OF_STOCK |
| SKU004 | HDMI Adapter | 5 | 5 | IN_STOCK |

CloudFormation xác nhận stack của lượt đầu đã `DELETE_COMPLETE` lúc 22:33:56. [Kế hoạch và bàn giao PostgreSQL](../../docs/plan-week3.md).

## Lượt kiểm thử chụp lại

Ngày 23/12/2026 (UTC+7), cùng tài khoản và Region. Stack dev tạo lúc 23:14:37 và cả 10 tài nguyên đạt `CREATE_COMPLETE`.

| Kiểm thử | Kết quả |
|---|---|
| Lambda và S3 | Lượt gọi thủ công bắt đầu lúc 23:16:16, request `52ed35bd-c70f-4588-9a22-7cb20e071045`, trả 4 dòng dữ liệu. Bucket `inventory-reports-24110008-dev-reports-c62nmhxhyrmn` hiển thị 4 đối tượng gồm một cặp CSV/PDF thủ công và một cặp theo lịch |
| EventBridge | CloudWatch ghi `source=aws.events` lúc 23:17:20, request `4d44d0f0-b42e-4bec-bd5c-e432a3526737`. Rule 1 phút hiển thị Disabled sau lần chạy |
| Bảo mật S3 | Versioning Enabled, SSE-S3, Block all public access On, Bucket owner enforced và từ chối truy cập thiếu HTTPS |
| CloudWatch và SNS | Lỗi có kiểm soát lúc 23:17:32, request `a5e9d798-2e1f-43de-9c94-59457fe388a9`. Errors chuyển OK → ALARM và gửi SNS thành công lúc 23:18:49. Gmail hiển thị thư lúc 23:18. Ảnh email lưu trong checklist thuộc lượt đầu. Duration và Throttles hiển thị OK tại thời điểm chụp |
| Minh chứng | 12 ảnh gốc do Nguyễn Gia Bảo chụp trong khoảng 23:20:40–23:21:55, xem [checklist](CHECKLIST_MINH_CHUNG.md) |

### Trạng thái dọn dẹp lượt cuối

- Stack `inventory-reports-24110008-dev`, ID `f33d8160-feeb-11f1-8f20-0effe789a717`.
- Bucket `inventory-reports-24110008-dev-reports-c62nmhxhyrmn`.
- Phiên hoàn thiện tài liệu không truy cập được phiên AWS. Trạng thái xác minh gần nhất của rule EventBridge là `Disabled` (ảnh chụp lúc 23:21:09). Việc làm trống bucket demo của lượt cuối, bao gồm các phiên bản và delete marker, và trạng thái `DELETE_COMPLETE` của stack lượt cuối vẫn chờ xác minh.
- Phạm vi dọn dẹp chỉ gồm tài nguyên demo của stack trên. Tài nguyên tuần 1, tuần 2 và SNS dùng chung nằm ngoài phạm vi.
