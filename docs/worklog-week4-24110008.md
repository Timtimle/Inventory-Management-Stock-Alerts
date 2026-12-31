# Worklog tuần 4 — Nguyễn Gia Bảo (24110008)

Ngày 31/12/2026 (UTC+7), nhánh `week4`. AWS Academy Learner Lab, account `459503953615`, region `us-east-1`.

## Phân công công việc

| Nội dung | Giờ phân công | Khung giờ có log, commit hoặc ảnh đối chiếu |
|---|---:|---|
| Overall testing | 3 giờ | 14:08 · 14:26–14:36 · 14:46 |
| Cost optimization và resource cleanup | 2 giờ | 14:23–14:25 · 14:36–14:38 · 15:05–15:07 |
| Report and demo | 3 giờ | 15:03–15:04 · 15:10–15:16 |
| Tổng | 8 giờ | |

## Nhật ký thực hiện

Các mốc lấy từ commit, log CloudShell và tên file ảnh.

| Mốc giờ | Nội dung và kết quả | Minh chứng / commit |
|---|---|---|
| 13:16–13:17 | Clone nhánh `week4` sau khi Khoa hoàn thành, kiểm tra Console Home | Trùng `5601918` |
| 14:08 | Thêm nguồn dữ liệu 10.000 SKU, tham số tối ưu, script kiểm thử. Unit tests 35/35 đạt | `6953fba` · `51c17db` · [log](../evidence/week4-24110008/unit-tests.txt) |
| 14:23 | Kiểm kê tài nguyên còn sót, đọc chi phí tháng 12 | [Chi phí](../evidence/week4-24110008/cost-analysis.md) |
| 14:25 | Làm trống S3 (4 phiên bản, 0 delete marker) và xóa stack lượt cuối của tuần 3, `DELETE_COMPLETE` | [Kết quả dọn](../evidence/week4-24110008/cleanup-results.md) |
| 14:26–14:36 | Triển khai lại từ template. Kiểm thử báo cáo, S3 Versioning, EventBridge, email tồn kho thấp và alarm | [Kết quả](../evidence/week4-24110008/results.md) |
| 14:36–14:38 | Đo Lambda ở 128, 256, 512 và 1.024 MB, chọn 512 MB | `491909c` |
| 14:46 | Cập nhật stack sang cấu hình tối ưu, chạy lại báo cáo 10.000 SKU trong 3,1 giây | [Kết quả](../evidence/week4-24110008/results.md) |
| 15:03–15:04 | Chụp 9 ảnh minh chứng khi stack kiểm thử còn chạy | [Checklist ảnh](../evidence/week4-24110008/CHECKLIST_MINH_CHUNG.md) |
| 15:05–15:07 | Xóa stack kiểm thử cùng 56 phiên bản file, kiểm kê lại tài khoản | [Kết quả dọn](../evidence/week4-24110008/cleanup-results.md) |
| 15:10–15:11 | Chụp 3 ảnh sau khi dọn | [Checklist ảnh](../evidence/week4-24110008/CHECKLIST_MINH_CHUNG.md) |
| 15:12 | Hoàn thiện báo cáo, kịch bản demo và minh chứng | `1722c30` · `5544a91` · `e1e54cb` · `1a0a663` |
| 15:16 | Đọc nhận xét tuần 3 của Thầy, bổ sung kết quả dọn S3 vào báo cáo | [Báo cáo tuần 4](BaoCaoTuan4.docx) |

## Tổng kết

- Kiểm thử trên AWS đạt ở các dịch vụ có trong tài khoản: S3, Lambda, EventBridge, SNS, CloudWatch, CloudFormation.
- Tài khoản này không có DynamoDB và API Gateway. Đồ án dùng PostgreSQL, API do Khoa triển khai và kiểm thử trên tài khoản riêng.
- Dashboard CloudWatch chiếm khoảng 91% chi phí tháng 12. Cấu hình mới giảm ước tính từ 3,30 xuống 0,30 USD/tháng.
- Việc còn chờ từ tuần 3 đã xong: S3 của stack lượt cuối đã làm trống, stack đã `DELETE_COMPLETE`.
- Tổng 8 giờ tính theo phân công. Khung giờ trong bảng là các mốc triển khai có thể đối chiếu.

## Phần có AI hỗ trợ

- Codex: clone nhánh, liệt kê tài nguyên ban đầu và chụp một ảnh Console Home. Ảnh này dính con trỏ nên không dùng.
- Claude: viết mã, script và unit tests, thao tác triển khai, kiểm thử, dọn tài nguyên trên AWS, tổng hợp số liệu và soạn tài liệu.
- Sinh viên: đăng nhập và cấp quyền tài khoản AWS, quyết định phạm vi, chụp ảnh minh chứng.

[Kết quả](../evidence/week4-24110008/results.md) · [Checklist ảnh](../evidence/week4-24110008/CHECKLIST_MINH_CHUNG.md) · [Chi phí](../evidence/week4-24110008/cost-analysis.md) · [Dọn tài nguyên](../evidence/week4-24110008/cleanup-results.md) · [Kịch bản demo](demo-week4-24110008.md)
