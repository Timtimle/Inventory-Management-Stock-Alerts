# Kết quả tuần 3 — Nguyễn Gia Bảo (24110008)

| Bài kiểm thử | Kết quả quan sát |
|---|---|
| Unit tests cục bộ | 6/6 đạt với Python 3.11. Kiểm tra trạng thái tồn, CSV Unicode, PDF nhiều trang, upload S3 giả lập, lỗi dev và đồng bộ mã inline |
| CloudFormation Validate | Console báo Valid |
| Tạo stack dev | `inventory-reports-24110008-dev`, bắt đầu 21:19:11 UTC+7. Quan sát lần cuối stack và EventBridge rule ở CREATE_IN_PROGRESS. Bucket, BucketPolicy, Lambda, log group, dashboard và ba alarms đã CREATE_COMPLETE |
| SNS | Đã xem topic tuần 2 `inventory-low-stock-24110008` có một subscription email Confirmed. Stack dev dùng ARN này |
| Invoke Lambda thủ công và qua lịch | Chưa chạy. Rule được yêu cầu ở trạng thái DISABLED |
| Tải và kiểm tra PDF/CSV S3 | Chưa thực hiện |
| Lỗi có kiểm soát, alarm transition, History, email và phục hồi | Chưa thực hiện |
| Chi phí | Console Home hiển thị chi phí tháng hiện tại 0,00 USD trước triển khai. Chưa kiểm tra sau triển khai |
| Minh chứng | 0 ảnh đạt yêu cầu màn hình desktop. Đã dừng thao tác desktop theo yêu cầu |

## Tài nguyên tại thời điểm dừng

| Tài nguyên | Trạng thái quan sát cuối |
|---|---|
| Stack dev | CREATE_IN_PROGRESS. Chưa dọn |
| EventBridge rule | CREATE_IN_PROGRESS. Tham số ScheduleState là DISABLED, chưa bật lịch |
| Quyền Lambda cho EventBridge | Chưa xác minh trạng thái cuối |
| Lambda và log group | CREATE_COMPLETE |
| S3 report bucket và policy | CREATE_COMPLETE. Chưa có invoke nào trong phiên này |
| CloudWatch Dashboard và ba alarms | CREATE_COMPLETE. Chưa kiểm thử metrics và alarm actions |
| SNS dùng lại | Topic tuần 2 và một subscription Confirmed |
| Tệp template staging | Đã lưu trong bucket staging CloudFormation có sẵn |

Chưa triển khai prod. Chưa tạo RDS hoặc dùng tài khoản của Khoa. [Kế hoạch và hướng dẫn bàn giao](../../docs/plan-week3.md).
