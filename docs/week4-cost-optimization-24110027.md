# Hiệu năng và chi phí RDS tuần 4

## Đo hiệu năng

Gửi 20 yêu cầu đã ký SigV4 tới `GET /inventory` từ cùng vùng AWS, tối đa 4 yêu cầu đồng thời. Ghi riêng HTTP 200, HTTP 429 và lỗi khác. Độ trễ gồm thời gian nhận toàn bộ thân phản hồi. Tính p50 và p95 từ các phản hồi HTTP 200. Đây là kiểm thử nhỏ trên Learner Lab, chưa đủ để suy ra năng lực tải tối đa.

## Tối ưu chi phí

| Hạng mục | Cách vận hành |
| --- | --- |
| RDS chính | Dùng `db.t3.micro`, Single-AZ cho demo. Bật trong cửa sổ kiểm thử và dừng sau demo. Khi dừng vẫn tính storage và backup. RDS tự khởi động lại sau tối đa 7 ngày. |
| RDS khôi phục | Dùng một bản nhỏ, private, chỉ trong thời gian diễn tập. Giữ snapshot nguồn. Xóa bản sao sau khi đã đối chiếu dữ liệu và ghi nhận kết quả. |
| S3 Gateway Endpoint | Dùng endpoint cho Lambda trong subnet private để ghi báo cáo. Gateway endpoint không có phí riêng. |
| EventBridge | Giữ lịch báo cáo ở `DISABLED` giữa các buổi demo để tránh gọi Lambda khi DB đang dừng. |
| Theo dõi chi phí | Đọc ngân sách Learner Lab ở đầu và cuối buổi. Không diễn giải chênh lệch dashboard thành hóa đơn chính xác của riêng bài thử vì dữ liệu có thể cập nhật trễ. |

[Hướng dẫn dừng RDS](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_StopInstance.html) · [S3 Gateway Endpoint](https://docs.aws.amazon.com/vpc/latest/privatelink/vpc-endpoints-s3.html)
