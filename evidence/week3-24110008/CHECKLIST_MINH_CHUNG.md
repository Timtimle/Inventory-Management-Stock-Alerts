# Checklist minh chứng tuần 3 — 24110008

AWS account `459503953615`, Region `us-east-1`. Ảnh gốc PNG 2560 × 1440 chụp một màn hình bằng Windows Snipping Tool ở chế độ Full screen vào ngày 23/12/2026. Giờ trong bảng lấy từ taskbar Windows, UTC+7. Thanh dấu trang đã ẩn. Một số ảnh vẫn có vệt con trỏ của phiên điều khiển, nội dung cần đối chiếu đọc được. Gmail được chụp ở danh sách đã lọc và đối chiếu với Account ID trong Alarm History. [Kết quả kiểm thử](results.md).

| Ảnh | Giờ chụp | Account ID | Region | Nội dung đối chiếu |
|---|---|---|---|---|
| [02-cloudformation-stack.png](02-cloudformation-stack.png) | 22:17 | 459503953615 | us-east-1 | Account ID, Region, stack và 10 tài nguyên CREATE_COMPLETE |
| [05-eventbridge-rule.png](05-eventbridge-rule.png) | 22:25 | 459503953615 | us-east-1 | Rule dev Disabled, lịch 1 phút |
| [06-cloudwatch-scheduled-logs.png](06-cloudwatch-scheduled-logs.png) | 22:23 | 459503953615 | us-east-1 | Python 3.12, hai lượt manual thành công, hai lượt aws.events và lỗi RuntimeError có kiểm soát |
| [07-s3-report-objects.png](07-s3-report-objects.png) | 22:24 | 459503953615 | us-east-1 | Tám đối tượng trong bốn cặp CSV/PDF |
| [09-s3-versioning-encryption.png](09-s3-versioning-encryption.png) | 22:28 | 459503953615 | us-east-1 | Bucket us-east-1, Versioning Enabled, SSE-S3 và tags |
| [09b-s3-public-access.png](09b-s3-public-access.png) | 22:26 | 459503953615 | us-east-1 | Block all public access On và Object Ownership Bucket owner enforced |
| [10-cloudwatch-dashboard.png](10-cloudwatch-dashboard.png) | 22:24 | 459503953615 | us-east-1 | Invocations, Errors, Throttles, Duration và Error Rate |
| [13-alarm-history.png](13-alarm-history.png) | 22:25 | 459503953615 | us-east-1 | Ba alarms, chuyển OK → ALARM → OK và SNS action thành công |
| [13b-sns-email.png](13b-sns-email.png) | 22:27 | Đối chiếu Alarm History | US East (N. Virginia) theo tiêu đề | Thư đến từ AWS Notifications lúc 21:32, khớp Errors Alarm |

Cặp báo cáo gốc tải từ S3 ở lần gọi thủ công đầu tiên · [PDF](sample-inventory-report.pdf) · [CSV](sample-inventory-report.csv).

Kiểm thử cục bộ đã ghi trong results và worklog. Trạng thái dọn dẹp được ghi nhận riêng sau khi xóa stack.
