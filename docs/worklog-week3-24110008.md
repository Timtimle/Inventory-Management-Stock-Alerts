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

Khung thời gian triển khai và thu thập minh chứng: 21:13–23:22, khoảng 2 giờ 09 phút tính từ mốc đầu đến mốc cuối, bao gồm các khoảng gián đoạn.

| Khung giờ (UTC+7) | Nội dung và kết quả | Minh chứng / commit |
|---|---|---|
| 21:13–21:33 | Rà soát tuần 2, xây dựng mã nguồn báo cáo và IaC, triển khai stack dev, unit tests 6/6; kiểm thử Lambda, S3, EventBridge, CloudWatch và SNS | 76a680c1ef4c0ea6d7937bed5feafeab1c99fa80 · dc636f1c482ab25db102094feb81ab02df2e5e48 |
| 22:17–22:34 | Thu thập minh chứng AWS, email, báo cáo PDF/CSV và dọn tài nguyên lượt đầu | [Kết quả kiểm thử](../evidence/week3-24110008/results.md) · 17e58b14b5f95d2a73be1fc3bcd0d5065c63f845 |
| 23:01 | Ghi nhận kết quả dọn S3 lượt đầu | [Ảnh S3](../evidence/week3-24110008/14-s3-empty-bucket.png) · 360c6edfb7e77da860f0b677268047567a1d4ac5 |
| 23:14–23:22 | Triển khai lại, kiểm thử báo cáo và cảnh báo SNS, tắt EventBridge. Nguyễn Gia Bảo tự chụp 12 ảnh bằng Windows Snipping Tool | [Checklist](../evidence/week3-24110008/CHECKLIST_MINH_CHUNG.md) · a3a5b9aff5cd6fd86ecb3cc224c29157c538b02e |

## Tổng kết

- Tổng thời gian làm việc: khoảng 7–8 giờ (ước tính của sinh viên, bao gồm nghiên cứu, chuẩn bị, triển khai, kiểm thử và hoàn thiện tài liệu).
- Các khoảng có mốc đối chiếu chi tiết: 16 phút 06 giây và khoảng 5 phút thu thập ảnh lượt đầu, đã tính trong tổng ước tính. [Nhật ký mốc chi tiết](https://github.com/Timtimle/Inventory-Management-Stock-Alerts/blob/6461dc5e6a7997fc2bbce9a0737aab1f1dc97c7e/docs/worklog-week3-24110008.md).
- Minh chứng: 14 ảnh
- AI hỗ trợ mã nguồn, cấu hình, kiểm thử, thu thập minh chứng lượt đầu và tài liệu.
- Dọn dẹp AWS: stack lượt đầu đã xóa thành công. EventBridge lượt cuối đã tắt; việc làm trống S3 và xác minh DELETE_COMPLETE của stack lượt cuối còn chờ.

[Checklist minh chứng](../evidence/week3-24110008/CHECKLIST_MINH_CHUNG.md) · [Kết quả kiểm thử](../evidence/week3-24110008/results.md)
