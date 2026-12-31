# Worklog tuần 4 — Nguyễn Gia Bảo (24110008)

Ngày 31/12/2026 (UTC+7), nhánh `week4`. AWS Academy Learner Lab, account `459503953615`, region `us-east-1`.

## Phân công công việc

| Nội dung | Giờ theo kế hoạch |
|---|---:|
| Overall testing | 3 giờ |
| Cost optimization và resource cleanup | 2 giờ |
| Report and demo | 3 giờ |
| Tổng | 8 giờ |

## Thời gian làm việc

| Hoạt động | Thời gian ngày 31/12 | Căn cứ |
|---|---|---|
| Nghiên cứu, đọc tài liệu | Không có log | Tự ước tính |
| Chuẩn bị môi trường | 13:16–13:17 | Clone nhánh `week4` tại `5601918`, kiểm tra Console Home |
| Viết mã, unit tests, xử lý lỗi | 13:57–14:08 · 14:38 | Phiên làm việc với Claude, `6953fba` · `51c17db` · `491909c` · [log 35/35](../evidence/week4-24110008/unit-tests.txt) |
| Kiểm thử và dọn tài nguyên trên AWS | 14:23–14:46 · 15:05–15:07 | [Log CloudShell](../evidence/week4-24110008/aws-results.jsonl) |
| Thu thập minh chứng | 15:03–15:04 · 15:10–15:11 | [12 ảnh](../evidence/week4-24110008/CHECKLIST_MINH_CHUNG.md) |
| Viết tài liệu, báo cáo | 15:12–15:20 · sửa lại từ 19:00 | Commit từ `1722c30` đến `b5d832a` |
| Rà soát báo cáo, tập demo | Không có log | Tự ước tính |

Các phần không có log do Bảo tự ước tính, khoảng 1–2 giờ mỗi phần, phần ngắn khoảng 30–40 phút. Vì chưa có nhật ký đối chiếu nên worklog không ghi tổng giờ thực tế.

## Kết quả kiểm thử kỹ thuật

Các mốc dưới đây là lúc chạy lệnh và chờ AWS xử lý, không đại diện cho toàn bộ thời gian làm việc.

| Mốc giờ | Nội dung và kết quả | Minh chứng / commit |
|---|---|---|
| 14:23 | Kiểm kê tài nguyên còn sót, đọc chi phí tháng 12 | [Chi phí](../evidence/week4-24110008/cost-analysis.md) |
| 14:25 | Làm trống S3 (4 phiên bản, 0 delete marker) và xóa stack lượt cuối của tuần 3, `DELETE_COMPLETE` | [Kết quả dọn](../evidence/week4-24110008/cleanup-results.md) |
| 14:26–14:36 | Triển khai lại từ template. Kiểm thử báo cáo, S3 Versioning, EventBridge, email tồn kho thấp và alarm | [Kết quả](../evidence/week4-24110008/results.md) |
| 14:36–14:38 | Đo Lambda ở 128, 256, 512 và 1.024 MB, chọn 512 MB | `491909c` |
| 14:46 | Cập nhật stack sang cấu hình tối ưu, chạy lại báo cáo 10.000 SKU trong 3,1 giây | [Kết quả](../evidence/week4-24110008/results.md) |
| 15:05–15:07 | Xóa stack kiểm thử cùng 56 phiên bản file, kiểm kê lại tài khoản | [Kết quả dọn](../evidence/week4-24110008/cleanup-results.md) |

## Tổng kết

- Kiểm thử trên AWS đạt ở các dịch vụ có trong tài khoản: S3, Lambda, EventBridge, SNS, CloudWatch, CloudFormation.
- Tài khoản này không có DynamoDB và API Gateway. Đồ án dùng PostgreSQL, API do Khoa triển khai và kiểm thử trên tài khoản riêng.
- Dashboard CloudWatch chiếm khoảng 91% chi phí tháng 12. Cấu hình mới giảm ước tính từ 3,30 xuống 0,30 USD/tháng.
- Việc còn chờ từ tuần 3 đã xong: S3 của stack lượt cuối đã làm trống, stack đã `DELETE_COMPLETE`.

## Phần có AI hỗ trợ

- Codex: clone nhánh, liệt kê tài nguyên ban đầu và chụp một ảnh Console Home. Ảnh này dính con trỏ nên không dùng.
- Claude: viết mã, script và unit tests, thao tác triển khai, kiểm thử, dọn tài nguyên trên AWS, tổng hợp số liệu và soạn tài liệu.
- Sinh viên: đăng nhập và cấp quyền tài khoản AWS, quyết định phạm vi, chụp ảnh minh chứng.

[Kết quả](../evidence/week4-24110008/results.md) · [Checklist ảnh](../evidence/week4-24110008/CHECKLIST_MINH_CHUNG.md) · [Chi phí](../evidence/week4-24110008/cost-analysis.md) · [Dọn tài nguyên](../evidence/week4-24110008/cleanup-results.md) · [Kịch bản demo](demo-week4-24110008.md)
