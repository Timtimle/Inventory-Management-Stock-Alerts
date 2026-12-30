# Minh chứng restore và dọn tài nguyên

**Nguồn** — Terminal AWS Academy Learner Lab, account `595433644752`, region `us-east-1`, ngày 30/12/2026. Các giờ trong bảng là UTC.

| Mốc | Quan sát |
| --- | --- |
| Snapshot nguồn | `inv-alerts-week3-24110027-snap` tạo 25/12/2026 lúc 05:27:34 UTC. Trạng thái `available`. |
| Bản sao | `inv-alerts-w4-restore-24110027`, private, mã hóa, Single-AZ, `db.t3.micro`. |
| RDS ghi InstanceCreateTime | 16:10:06 |
| Kiểm tra thấy `available` | 16:16:25, khoảng 6 phút 19 giây từ InstanceCreateTime. |
| Xác minh dữ liệu thành công | 16:16:38, khoảng 6 phút 32 giây từ InstanceCreateTime. Đây là thời gian quan sát dựa trên timestamp AWS, không phải SLA. |

Lambda dùng endpoint của bản restore, kết nối TLSv1.3 qua CA RDS và đọc đúng hai dòng. `SKU-TEST-1797521268` và `SKU-W3-1798175753` đều có tồn 4, khớp [CSV tuần 3](../week3-24110027/sample-inventory-report-rds.csv). SKU tạo sau snapshot không nằm trong bản restore. Lambda kiểm tra tạm đã được xóa sau khi xác minh.

Sau khi dọn, bản restore đã biến mất khỏi danh sách Databases và RDS chính hiện `Stopped temporarily`. Snapshot nguồn vẫn `available` và được mã hóa. EventBridge báo cáo `DISABLED`. Danh sách VPC endpoint chỉ có loại `Gateway`. Đã End Lab, Vocareum hiển thị `Terminated` và đồng hồ `00:00`.
