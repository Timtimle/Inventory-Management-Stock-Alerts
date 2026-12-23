# Worklog tuần 3 — Nguyễn Gia Bảo (24110008)

Ngày 23/12/2026 (UTC+7).

## Phân công công việc

| Nội dung | Thời gian dự kiến |
|---|---:|
| Báo cáo tự động PDF/CSV, Lambda, EventBridge và S3 | 3 giờ |
| CloudWatch Dashboard, Alarms và SNS | 3 giờ |
| CloudFormation, kiểm thử và minh chứng | 2 giờ |
| Tổng | 8 giờ |

## Nhật ký thực hiện

| Thời gian | Thời lượng ghi nhận | Nội dung và kết quả | Minh chứng / commit |
|---|---:|---|---|
| 21:13:16–21:17:04 | 3 phút 48 giây | Rà soát tuần 2, xây dựng mã nguồn báo cáo và IaC; unit tests đạt 6/6 | 76a680c1ef4c0ea6d7937bed5feafeab1c99fa80 · dc636f1c482ab25db102094feb81ab02df2e5e48 |
| 21:18:20–21:19:11 | 51 giây | Validate CloudFormation, tạo stack dev, kiểm tra SNS subscription | dc636f1c482ab25db102094feb81ab02df2e5e48 |
| 21:27:47–21:33:10 | 5 phút 23 giây | Kiểm thử Lambda, PDF/CSV, EventBridge, CloudWatch Alarm và email SNS | [Kết quả kiểm thử](../evidence/week3-24110008/results.md) · dc636f1c482ab25db102094feb81ab02df2e5e48 |
| 22:17 | — | Thu thập minh chứng stack và 10 tài nguyên đã tạo thành công | [Ảnh lượt đầu](https://github.com/Timtimle/Inventory-Management-Stock-Alerts/blob/17e58b14b5f95d2a73be1fc3bcd0d5065c63f845/evidence/week3-24110008/02-cloudformation-stack.png) |
| 22:23–22:28 | Khoảng 5 phút | Thu thập ảnh AWS, email và báo cáo mẫu | 17e58b14b5f95d2a73be1fc3bcd0d5065c63f845 |
| 22:33:19–22:33:56 | 37 giây | Dọn tài nguyên demo lượt đầu, stack DELETE_COMPLETE | [Kết quả kiểm thử](../evidence/week3-24110008/results.md) |
| 23:01 | — | Ghi nhận kết quả dọn S3 lượt đầu | [Ảnh S3](../evidence/week3-24110008/14-s3-empty-bucket.png) · 360c6edfb7e77da860f0b677268047567a1d4ac5 |
| 23:14:37–23:18:49 | 4 phút 12 giây | Triển khai lại stack dev, kiểm thử báo cáo và cảnh báo SNS, tắt EventBridge | [Kết quả kiểm thử](../evidence/week3-24110008/results.md) |
| 23:20:40–23:21:55 | 1 phút 15 giây | Nguyễn Gia Bảo trực tiếp chụp 12 ảnh minh chứng bằng Windows Snipping Tool | [Checklist](../evidence/week3-24110008/CHECKLIST_MINH_CHUNG.md) · a3a5b9aff5cd6fd86ecb3cc224c29157c538b02e |

## Tổng kết

- Tổng thời gian làm việc: khoảng 8 giờ (ước tính do sinh viên xác nhận, bao gồm nghiên cứu, chuẩn bị, triển khai, kiểm thử và hoàn thiện tài liệu).
- Thời gian có mốc đối chiếu: 16 phút 06 giây và khoảng 5 phút thu thập ảnh lượt đầu; đã nằm trong tổng ước tính trên.
- Minh chứng: 14 ảnh, gồm 12 ảnh do Nguyễn Gia Bảo tự chụp ở lượt cuối và 2 ảnh giữ từ lượt đầu.
- AI hỗ trợ mã nguồn, cấu hình, kiểm thử, thu thập minh chứng lượt đầu và tài liệu.
- Dọn dẹp AWS: stack lượt đầu đã xóa thành công. EventBridge lượt cuối đã tắt; việc làm trống S3 và xác minh DELETE_COMPLETE của stack lượt cuối còn chờ.

[Checklist minh chứng](../evidence/week3-24110008/CHECKLIST_MINH_CHUNG.md) · [Kết quả kiểm thử](../evidence/week3-24110008/results.md)
