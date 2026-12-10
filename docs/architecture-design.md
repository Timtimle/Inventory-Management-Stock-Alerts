# Thiết kế kiến trúc hệ thống – Tuần 1

**Người phụ trách:** Nguyễn Gia Bảo – 24110008  
**Sơ đồ hiện có:** [Ảnh kiến trúc AWS](inventory-aws-native.drawio.png)  
**Phạm vi tuần 1:** Hoàn thành thiết kế kiến trúc hệ thống; các thành phần ứng dụng được triển khai trong các giai đoạn tiếp theo.

## 1. Yêu cầu chức năng

Quản lý sản phẩm và SKU; nhập/xuất kho có lịch sử; theo dõi tồn hiện tại và ngưỡng cảnh báo; kiểm tra tồn thấp theo lịch, gửi SNS; tạo báo cáo định kỳ dạng CSV/PDF trên S3.

## 2. Luồng xử lý

**Nhập/xuất kho:** Người dùng → API Gateway → Lambda API → RDS PostgreSQL. API xác thực dữ liệu, thao tác trong transaction và trả tồn kho sau cập nhật. Khi xuất quá số lượng, transaction phải rollback.

**Cảnh báo tồn thấp:** EventBridge theo lịch → Lambda kiểm tra `inventory.quantity_on_hand <= products.reorder_threshold` → SNS → người nhận đã xác nhận subscription. Cần chống gửi lặp cảnh báo cho cùng trạng thái tồn.

**Báo cáo:** EventBridge theo lịch → Lambda tổng hợp nhập/xuất → CSV/PDF → S3. S3 Bucket đã được cấu hình Versioning trong tuần 1. Chức năng tạo báo cáo định kỳ sẽ được triển khai ở giai đoạn tiếp theo.

## 3. Phân tầng mạng và bảo mật

Hạ tầng nền tảng là VPC `10.0.0.0/16`, 2 public + 2 private subnets trên 2 AZ. Đề xuất RDS nằm trong private subnets; DB security group chỉ mở cổng 5432 cho backend. SNS/S3 không tự truy cập được từ Lambda private nếu không thiết kế kết nối ra phù hợp. VPC endpoints trên sơ đồ mang ý nghĩa **thành phần dự kiến**, chưa có trong CloudFormation tuần 1.

## 4. Giám sát, khôi phục, kiểm thử

- CloudWatch: Lambda Errors, Duration/Throttles, RDS CPUUtilization/FreeStorageSpace; ReplicaLag chỉ theo dõi nếu thật sự có read replica.
- Disaster Recovery: RDS automated backups, snapshot restore drill, S3 Versioning; đo RTO/RPO khi thực hành.
- Load test: tạo dữ liệu 10.000 SKU, phát ít nhất 500 API requests đồng thời, ghi throughput, p95 latency, errors và phân tích bottleneck.
- IaC: mở rộng `infra/foundation-vpc-s3.yaml` ở các tuần sau để có backend, DB, schedule, alerts và nhiều môi trường.

## 5. Trạng thái xác minh tuần 1

| Thành phần | Mức độ hoàn thành |
| --- | --- |
| Sơ đồ kiến trúc + phân tích luồng | Đã thiết kế |
| CloudFormation VPC + S3 trên AWS account 24110027 | Đã triển khai, có ảnh minh chứng |
| Khảo sát LabRole/Lambda/RDS trên account 24110008 | Đã khảo sát, có ảnh IAM |
| API, PostgreSQL, EventBridge jobs, SNS alerts, report jobs | Chưa triển khai, kế hoạch tuần sau |

**Kế hoạch tích hợp:** Nhóm sẽ thống nhất một môi trường AWS Academy Learner Lab để triển khai các thành phần backend, cơ sở dữ liệu và dịch vụ liên quan. Ưu tiên tận dụng hạ tầng VPC và S3 đã hoàn thành trong tuần 1.
