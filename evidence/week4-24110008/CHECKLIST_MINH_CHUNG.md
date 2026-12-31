# Checklist minh chứng tuần 4 — 24110008

AWS account `459503953615`, region `us-east-1`. Nguyễn Gia Bảo chụp toàn màn hình bằng công cụ chụp của Windows ngày 31/12/2026, độ phân giải gốc 2560 × 1440. Giờ chụp (UTC+7) lấy từ tên file gốc và khớp đồng hồ trên taskbar. Ảnh chỉ được đổi tên, không cắt ghép hay chỉnh sửa.

| Ảnh | Giờ chụp | Account ID | Region | Nội dung đối chiếu |
|---|---|---|---|---|
| [01-cloudshell-test-results.png](01-cloudshell-test-results.png) | 15:03:50 | Có | Có | Báo cáo 10.000 SKU trước và sau tối ưu, S3 Versioning, EventBridge, cảnh báo tồn thấp, alarm, bảng đo bộ nhớ Lambda |
| [02-cloudformation-resources.png](02-cloudformation-resources.png) | 15:03:55 | Có | Có | Stack báo cáo `UPDATE_COMPLETE`, 9 tài nguyên |
| [03-sns-emails.png](03-sns-emails.png) | 15:04:01 | Đối chiếu ảnh 01 | Theo tiêu đề thư | Ba thư AWS lúc 14:28, 14:29 và 14:31. Thư SKU001 có mã request `a11b8082-…` khớp log |
| [04-lambda-configuration.png](04-lambda-configuration.png) | 15:04:05 | Có | Có | Lambda 512 MB, timeout 15 giây |
| [05-s3-versions-restored.png](05-s3-versions-restored.png) | 15:04:09 | Có | Có | Ba phiên bản của file CSV: bản gốc 488,9 KB, bản ghi đè 22 byte, bản đã khôi phục 488,9 KB |
| [06-eventbridge-disabled.png](06-eventbridge-disabled.png) | 15:04:14 | Có | Có | Rule `Disabled`, lịch mỗi ngày lúc 00:00 UTC |
| [07-cloudwatch-logs.png](07-cloudwatch-logs.png) | 15:04:18 | Có | Có | Dòng REPORT của các lượt chạy và lượt `aws.events` |
| [08-alarm-history.png](08-alarm-history.png) | 15:04:22 | Có | Có | Errors chuyển OK → ALARM → OK, gửi SNS thành công lúc 14:31:32 |
| [09-console-home-cost.png](09-console-home-cost.png) | 15:04:26 | Có | Có | Chi phí tháng 12 là 0,77 USD, chủ yếu từ CloudWatch |
| [10-cleanup-results.png](10-cleanup-results.png) | 15:10:52 | Có | Có | Chi tiết chi phí, hai lần dọn stack và kiểm kê cuối |
| [11-cloudformation-deleted-stacks.png](11-cloudformation-deleted-stacks.png) | 15:10:57 | Có | Có | Ba lượt triển khai stack báo cáo đều `DELETE_COMPLETE` |
| [12-s3-buckets-after-cleanup.png](12-s3-buckets-after-cleanup.png) | 15:11:01 | Có | Có | Không còn bucket báo cáo |

Ảnh 01 đến 09 chụp khi stack kiểm thử còn chạy. Ảnh 10 đến 12 chụp sau khi dọn xong lúc 15:06:30.

Các file khác: [log unit test](unit-tests.txt) · [dữ liệu gốc từ CloudShell](aws-results.jsonl), SHA-256 `ec24bdcd0e8dede48e7b7b2792f87d704594a5850e5bd8c5618774ab062671da`.

[Kết quả kiểm thử](results.md) · [Chi phí](cost-analysis.md) · [Dọn tài nguyên](cleanup-results.md)
