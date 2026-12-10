# Thiết kế kiến trúc hệ thống – Tuần 1

**Người phụ trách:** Nguyễn Gia Bảo – 24110008  
**Sơ đồ hiện có:** [Ảnh kiến trúc AWS](inventory-aws-native.drawio.png)  
**Nội dung:** Thiết kế kiến trúc AWS cho hệ thống quản lý kho, cảnh báo tồn kho thấp và tạo báo cáo định kỳ.

## 1. Yêu cầu chức năng

Quản lý sản phẩm và SKU; nhập/xuất kho có lịch sử; theo dõi tồn hiện tại và ngưỡng cảnh báo; kiểm tra tồn thấp theo lịch, gửi SNS; tạo báo cáo định kỳ dạng CSV/PDF trên S3.

## 2. Luồng xử lý

**Nhập/xuất kho:** Người dùng → API Gateway → Lambda API → RDS PostgreSQL. API xác thực dữ liệu, thao tác trong transaction và trả tồn kho sau cập nhật. Khi xuất quá số lượng, transaction phải rollback.

**Cảnh báo tồn thấp:** EventBridge theo lịch → Lambda kiểm tra `inventory.quantity_on_hand <= products.reorder_threshold` → SNS → người nhận đã xác nhận subscription. Cần chống gửi lặp cảnh báo cho cùng trạng thái tồn.

**Báo cáo định kỳ:** EventBridge kích hoạt Lambda tổng hợp dữ liệu nhập xuất kho, tạo báo cáo CSV/PDF và lưu lên S3. Bucket lưu trữ được cấu hình Versioning để quản lý các phiên bản báo cáo.

## 3. Phân tầng mạng và bảo mật

Hệ thống sử dụng VPC `10.0.0.0/16` với 2 public subnets và 2 private subnets trên 2 Availability Zone. RDS PostgreSQL được bố trí trong private subnets; Security Group của cơ sở dữ liệu chỉ cho phép kết nối TCP 5432 từ backend. Các Lambda cần truy cập S3/SNS thông qua kết nối mạng phù hợp.

## 4. Giám sát, khôi phục, kiểm thử

- CloudWatch: Lambda Errors, Duration/Throttles, RDS CPUUtilization/FreeStorageSpace; ReplicaLag chỉ theo dõi nếu thật sự có read replica.
- Disaster Recovery: RDS automated backups, snapshot restore drill, S3 Versioning; đo RTO/RPO khi thực hành.
- Load test: tạo dữ liệu 10.000 SKU, phát ít nhất 500 API requests đồng thời, ghi throughput, p95 latency, errors và phân tích bottleneck.
- IaC: mở rộng `infra/foundation-vpc-s3.yaml` ở các tuần sau để có backend, DB, schedule, alerts và nhiều môi trường.

## 5. Kết quả tuần 1

| Thành phần | Mức độ hoàn thành |
| --- | --- |
| Sơ đồ kiến trúc + phân tích luồng | Đã thiết kế |
| CloudFormation VPC + S3 trên AWS account 24110027 | Đã triển khai, có ảnh minh chứng |
| Khảo sát LabRole/Lambda/RDS trên account 24110008 | Đã khảo sát, có ảnh IAM |
| API backend, PostgreSQL, lịch EventBridge và SNS | Kế hoạch triển khai tuần 2 |

**Kế hoạch tích hợp:** Nhóm sẽ thống nhất một môi trường AWS Academy Learner Lab để triển khai các thành phần backend, cơ sở dữ liệu và dịch vụ liên quan. Ưu tiên tận dụng hạ tầng VPC và S3 đã hoàn thành trong tuần 1.
