# Checklist minh chứng tuần 3 — 24110008

AWS account `459503953615`, Region `us-east-1`. Các ảnh PNG gốc 2560 × 1440 được chụp bằng Windows Snipping Tool ngày 23/12/2026. Giờ chụp ảnh mới (UTC+7) lấy từ tên tệp gốc và được đối chiếu đến phút với taskbar. Hai ảnh từ đợt trước được ghi riêng bên dưới. [Kết quả kiểm thử](results.md).

| Ảnh | Giờ chụp | Account ID | Region | Nội dung đối chiếu |
|---|---|---|---|---|
| [02-cloudformation-stack.png](02-cloudformation-stack.png) | 23:20:40 | 459503953615 | us-east-1 | Stack dev và 10 tài nguyên CREATE_COMPLETE |
| [04-lambda-test.png](04-lambda-test.png) | 23:21:04 | 459503953615 | us-east-1 | Lambda Test đồng bộ thành công với sự kiện {} |
| [05-eventbridge-rule.png](05-eventbridge-rule.png) | 23:21:09 | 459503953615 | us-east-1 | Rule chạy mỗi phút, hiển thị Disabled sau kiểm thử |
| [06-cloudwatch-scheduled-logs.png](06-cloudwatch-scheduled-logs.png) | 23:21:32 | 459503953615 | us-east-1 | Python 3.12, lần gọi manual, lần gọi aws.events và RuntimeError có kiểm soát |
| [07-s3-report-objects.png](07-s3-report-objects.png) | 23:20:46 | 459503953615 | us-east-1 | Bốn đối tượng S3 gồm hai cặp CSV/PDF từ lần gọi thủ công và theo lịch |
| [09-s3-versioning-encryption.png](09-s3-versioning-encryption.png) | 23:20:53 | 459503953615 | us-east-1 | Bucket us-east-1, Versioning Enabled, SSE-S3 và tags |
| [09b-s3-public-access.png](09b-s3-public-access.png) | 23:20:59 | 459503953615 | us-east-1 | Block all public access On, Bucket owner enforced và policy từ chối kết nối thiếu HTTPS |
| [10-cloudwatch-dashboard.png](10-cloudwatch-dashboard.png) | 23:21:27 | 459503953615 | us-east-1 | Invocations, Errors, Throttles, Duration và Error Rate |
| [11-cloudwatch-alarms.png](11-cloudwatch-alarms.png) | 23:21:50 | 459503953615 | us-east-1 | Ba alarm và ngưỡng cho Errors, Duration và Throttles |
| [12-lambda-controlled-error.png](12-lambda-controlled-error.png) | 23:21:37 | 459503953615 | us-east-1 | Lambda Test báo lỗi với sự kiện force_error |
| [13-alarm-history.png](13-alarm-history.png) | 23:21:14 | 459503953615 | us-east-1 | Errors chuyển OK → ALARM và gửi SNS thành công lúc 23:18:49 UTC+7 |
| [13a-sns-subscription-confirmed.png](13a-sns-subscription-confirmed.png) | 23:21:55 | 459503953615 | us-east-1 | SNS topic dùng chung có một đăng ký email Confirmed |
| [13b-sns-email.png](13b-sns-email.png) | 22:27 | Đối chiếu Alarm History | US East (N. Virginia) theo tiêu đề | Thư đến từ AWS Notifications lúc 21:32, khớp Errors Alarm |
| [14-s3-empty-bucket.png](14-s3-empty-bucket.png) | 23:01 | 459503953615 | us-east-1 | S3 xác nhận đã xóa 8 đối tượng (5,2 KB), 0 lỗi |

Ảnh 13b giữ từ lượt kiểm thử đầu. Ảnh Gmail chụp lúc 23:21:45 hiển thị thư mới nhận lúc 23:18 và có hộp nhắc bật thông báo. Ảnh 14 ghi kết quả dọn bucket của lượt đầu. CloudFormation xác nhận stack của lượt đó đã `DELETE_COMPLETE` lúc 22:33:56 (UTC+7).

Báo cáo gốc từ lượt kiểm thử đầu · [PDF](sample-inventory-report.pdf) · [CSV](sample-inventory-report.csv).

Đối chiếu bộ 14 ảnh với kết quả kiểm thử gồm 12 ảnh lượt cuối và hai ảnh lượt đầu. Ảnh 14 chỉ minh chứng cho bucket lượt đầu. Phiên hoàn thiện tài liệu không truy cập được phiên AWS. Trạng thái xác minh gần nhất của rule EventBridge là `Disabled` (ảnh chụp lúc 23:21:09). Việc làm trống bucket demo của lượt cuối, bao gồm các phiên bản và delete marker, và trạng thái `DELETE_COMPLETE` của stack lượt cuối vẫn chờ xác minh.
