# Kết quả kiểm thử tuần 4 — Nguyễn Gia Bảo (24110008)

Ngày 31/12/2026, giờ Việt Nam (UTC+7). AWS Academy Learner Lab, account `459503953615`, region `us-east-1`.

## Kết quả offline

Chạy trên máy cá nhân bằng Python 3.10.12, không gọi AWS.

| Kiểm thử | Kết quả |
|---|---|
| Unit tests toàn repo | 35/35 đạt, gồm 9 test mới của tuần 4. [Log](unit-tests.txt) |
| Tạo báo cáo 10.000 SKU, 10 lượt | Trung vị 308 ms, chậm nhất 332 ms. PDF chiếm khoảng 295 ms |
| Bộ nhớ Python cấp phát khi tạo báo cáo | Cao nhất 7,3 MB |

Dữ liệu mẫu được sinh cố định: 200 SKU hết hàng, 1.800 SKU dưới ngưỡng, 8.000 SKU còn hàng. Test cũng thử bỏ bớt một dòng và sửa một dòng để chắc rằng bước đối chiếu phát hiện được sai lệch.

## Kết quả trên AWS

| Dịch vụ | Kiểm thử | Kết quả quan sát | Ảnh |
|---|---|---|---|
| CloudFormation | Xóa stack cũ, tạo lại từ template, cập nhật cấu hình tối ưu | `CREATE_COMPLETE` sau 96 giây với 10 tài nguyên. `UPDATE_COMPLETE` sau 21 giây, còn 9 tài nguyên vì đã tắt dashboard. Drift `IN_SYNC` | [02](02-cloudformation-resources.png) |
| Lambda và S3 | Tạo báo cáo 10.000 SKU, tải CSV/PDF từ S3 rồi so với dữ liệu nguồn | Đủ 10.000 dòng ở cả hai file, PDF 223 trang. CSV 500.639 byte, PDF 988.401 byte | [01](01-cloudshell-test-results.png) |
| S3 Versioning | Ghi đè nhầm rồi xóa nhầm file CSV | Khôi phục được cả hai lần, SHA-256 trùng bản gốc. Thời gian lần lượt 0,09 và 0,05 giây | [05](05-s3-versions-restored.png) |
| EventBridge | Bật rule 1 phút, chờ một lượt chạy, tắt rule | Log ghi `source=aws.events`, request `fe993b0b-f1e0-4595-8a25-de7aaccb5e80`, 10.000 dòng. Rule trở về `DISABLED` | [06](06-eventbridge-disabled.png) |
| SNS, cảnh báo tồn thấp | EventBridge gọi Lambda tuần 2 với SKU001, tồn 3, ngưỡng 5 | MessageId `13f7d2e5-8a79-56cb-9576-b1558ce1e8ce`. Gmail nhận lúc 14:29, mã request trong thư khớp log | [03](03-sns-emails.png) |
| CloudWatch Alarm | Gọi lỗi có kiểm soát `force_error` | Errors sang `ALARM` lúc 14:31:32, gửi SNS, về `OK` lúc 14:36:32. Gmail nhận lúc 14:31 | [08](08-alarm-history.png) |
| CloudWatch Logs | Lọc dòng REPORT và `aws.events` | Có đủ log của các lượt chạy ở bốn mức bộ nhớ | [07](07-cloudwatch-logs.png) |

Trong đợt kiểm thử, topic SNS ghi nhận 3 tin gửi, 3 tin giao thành công, 0 tin lỗi. Hộp thư sinh viên có đúng 3 thư lúc 14:28, 14:29 và 14:31.

### Dịch vụ không có trong tài khoản này

- **DynamoDB.** Đồ án dùng PostgreSQL nên không có bảng DynamoDB nào. Lệnh liệt kê trả về danh sách rỗng.
- **API Gateway.** Backend và RDS do Mai Anh Khoa triển khai trên tài khoản riêng. Tài khoản 24110008 không có API nào nên phần này không kiểm thử lại. Kết quả của Khoa nằm ở [e2e-performance.md](../week4-24110027/e2e-performance.md).

## Thời gian và bộ nhớ với 10.000 SKU

Mỗi mức chạy 6 lượt, gồm 1 lượt khởi động nguội và 5 lượt sau đó. Số liệu lấy từ dòng REPORT của Lambda.

| Bộ nhớ cấp | Lượt nguội | Trung vị 5 lượt sau | Chậm nhất trong 5 lượt sau | Bộ nhớ dùng cao nhất |
|---:|---:|---:|---:|---:|
| 128 MB | 13.003 ms | 5.933 ms | 6.751 ms | 100 MB |
| 256 MB | 6.123 ms | 3.271 ms | 3.507 ms | 101 MB |
| 512 MB | 3.158 ms | 1.688 ms | 1.893 ms | 101 MB |
| 1.024 MB | 1.576 ms | 911 ms | 978 ms | 101 MB |

Với cấu hình tuần 3 (128 MB), báo cáo vẫn đủ dữ liệu nhưng mất hơn 13 giây. Ngưỡng của alarm Duration là 10 giây, nên lượt chạy đầu tiên đã làm alarm báo động lúc 14:28:26 và gửi một email. Bộ nhớ dùng thật chỉ khoảng 100 MB. Lambda chậm vì CPU được cấp theo bộ nhớ.

Sau khi chuyển sang 512 MB và timeout 15 giây, lượt nguội mất 3.121 ms, dữ liệu vẫn đủ (request `7246c54d-2baa-42e1-b97b-2fb81c8b94cb`).

## Giới hạn

- Dữ liệu 10.000 SKU do Lambda tự sinh, chưa đọc từ PostgreSQL.
- Mỗi mức bộ nhớ chỉ đo 6 lượt, đủ để chọn cấu hình cho demo nhưng chưa phải kiểm thử tải.
- PDF bỏ dấu tiếng Việt do dùng font Courier có sẵn. CSV giữ nguyên dấu.

[Checklist ảnh](CHECKLIST_MINH_CHUNG.md) · [Chi phí](cost-analysis.md) · [Dọn tài nguyên](cleanup-results.md) · [Dữ liệu gốc từ CloudShell](aws-results.jsonl)
