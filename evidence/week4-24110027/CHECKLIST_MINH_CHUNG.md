# Checklist minh chứng tuần 4 — 24110027

- **Đề tài** — Inventory Management System with Stock Alerts
- **Tài khoản Learner Lab** — `595433644752`
- **AWS Region** — `us-east-1` (N. Virginia)
- **Ngày kiểm thử** — 30/12/2026
- **Nhánh Git** — `week4`

| Mục | Giờ UTC / UTC+07 ngày 30/12 | Minh chứng |
| --- | --- | --- |
| PDF và CSV đọc từ RDS | 16:15:41 / 23:15:41 | [Tên hai object S3 và kết quả đối chiếu SKU](e2e-performance.md) |
| API SigV4, nhập/xuất, rollback và hiệu năng | 16:15:45 / 23:15:45 | [Ảnh log AWS](02-aws-e2e-benchmark-log.jpg) · [Kết quả chi tiết](e2e-performance.md) |
| Khôi phục snapshot, kiểm tra dữ liệu qua TLS | 16:10:06–16:16:38 / 23:10:06–23:16:38 | [Ảnh log restore AWS](03-aws-restore-cleanup-log.jpg) · [Mốc tạo RDS restore và hai SKU được đối chiếu](restore-cleanup.md) |
| Dọn bản restore và dừng RDS chính | 16:17:57–16:18:58 / 23:17:57–23:18:58, sau đó xác nhận hoàn tất | [Ảnh log lệnh dọn](03-aws-restore-cleanup-log.jpg) · [Kết quả kiểm tra trạng thái và snapshot nguồn](restore-cleanup.md) |
| Kết thúc Learner Lab | Đã xác nhận sau khi dọn | [Ảnh Vocareum, đồng hồ 00:00](01-learner-lab-ended.jpg) |

Ba ảnh được chụp ngày **31/12/2026 (UTC+07)**. Ảnh 01 chụp trạng thái lab sau khi kết thúc phiên kiểm thử. Ảnh 02 và 03 chụp lại log gốc ngày 30/12 từ terminal Learner Lab. Trong ảnh 03, `23:17:57 +0700` là thời điểm ghi cuối của file log lệnh dọn. Các chữ `deleting` và `stopping` là trạng thái khi AWS tiếp nhận yêu cầu.

- [Worklog và khung giờ](../../docs/worklog-week4-24110027.md)
- [Kịch bản demo backend](../../docs/demo-backend-week4-24110027.md)
