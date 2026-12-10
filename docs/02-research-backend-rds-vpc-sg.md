# Nghiên cứu backend, PostgreSQL và mạng – Tuần 1

**Đề tài:** Inventory Management System with Stock Alerts  
**Phụ trách:** Nguyễn Gia Bảo (24110008)  
**Phạm vi:** Nghiên cứu và đề xuất cấu hình. Chưa triển khai API hoặc cơ sở dữ liệu ứng dụng.

## 1. Lựa chọn backend

Hệ thống cần xử lý danh mục sản phẩm, nhập/xuất kho, xem số lượng còn và cung cấp dữ liệu cho các chức năng cảnh báo, báo cáo.

| Tiêu chí | API Gateway + Lambda | Elastic Beanstalk |
| --- | --- | --- |
| Vận hành | Không duy trì máy chủ API thường trực | Vận hành ứng dụng trên EC2 |
| Khả năng phân tách | Thuận tiện tách API, cảnh báo và báo cáo theo hàm | Thuận tiện giữ một dịch vụ API chạy dài hạn |
| Kết nối RDS | Cần quản lý connection pooling, concurrency và mạng VPC | Cần quản lý tài nguyên EC2, cấu hình kết nối |
| Kiểm thử tải | Phải kiểm tra giới hạn Lambda trong Learner Lab | Phải kiểm tra khả năng mở rộng và chi phí instance |

**Hướng thiết kế tuần 1:** API Gateway + Lambda. Đây là lựa chọn kiến trúc, không phải kết quả kiểm thử đã đạt. Yêu cầu tối thiểu 500 yêu cầu API đồng thời sẽ được đánh giá ở những tuần sau; nếu Learner Lab giới hạn số môi trường Lambda chạy đồng thời thì cần đo throttling, throughput và p95, cân nhắc chuyển API sang Beanstalk. Lambda theo lịch vẫn dùng cho stock alerts và báo cáo.

## 2. Cơ sở dữ liệu RDS PostgreSQL

Thiết kế schema ở mức đề xuất:

| Bảng | Trường hoặc trách nhiệm |
| --- | --- |
| `products` | `id`, `sku` (unique), `name`, `reorder_threshold`, `is_active` |
| `inventory` | `product_id`, `quantity_on_hand`, `updated_at` |
| `stock_transactions` | `product_id`, `type` (IN/OUT), `quantity`, `created_at` |
| `stock_alerts` | `product_id`, `quantity`, `sent_at`, `status` |

Nhập/xuất cần transaction CSDL: khóa bản ghi tồn kho, kiểm tra số lượng, ghi lịch sử và cập nhật tồn trong cùng transaction; không cho số lượng âm. Cần index cho SKU và kiểm tra truy vấn tồn thấp với dữ liệu 10.000 SKU ở giai đoạn kiểm thử.

Đề xuất RDS PostgreSQL đặt ở private subnets, không public access; bật automated backup và theo dõi CPU, free storage. Phạm vi triển khai tuần 1 tập trung vào hạ tầng mạng và lưu trữ S3. RDS PostgreSQL, cơ chế sao lưu và kiểm thử phục hồi được đưa vào kế hoạch triển khai các tuần tiếp theo.

## 3. VPC, Subnets, Security Groups

Theo template `infra/foundation-vpc-s3.yaml`, thành viên Mai Anh Khoa đã triển khai trên AWS Academy Learner Lab: VPC `10.0.0.0/16`, hai public subnets, hai private subnets trên 2 AZ, route tables và internet gateway. Xem ảnh `evidence/week1-24110027/` và trạng thái CloudFormation `CREATE_COMPLETE`.

Phương án tích hợp:
- Backend Lambda cần truy cập RDS trong VPC; RDS chỉ cho phép **TCP 5432 từ security group của backend**, không mở `0.0.0.0/0`.
- Khi Lambda ở private subnet cần gọi SNS/S3, thiết kế thêm kết nối thích hợp (VPC endpoints hoặc NAT, tùy điều kiện Lab). **VPC endpoints chưa được triển khai trong tuần 1**.
- Không ghi mật khẩu CSDL hoặc token AWS trong GitHub.
- Trong tuần 1, các thành viên sử dụng tài khoản AWS Academy Learner Lab cá nhân để thực hiện các nội dung được phân công. Hạ tầng VPC và S3 được triển khai trên môi trường của thành viên Mai Anh Khoa. Nhóm sẽ thống nhất môi trường AWS sử dụng cho giai đoạn tích hợp backend và cơ sở dữ liệu ở tuần tiếp theo.

## 4. Quyết định và vấn đề cần xác minh

1. Chọn PostgreSQL vì cần tính nhất quán khi nhập/xuất tồn kho.
2. Tách API, Lambda kiểm tra tồn thấp và Lambda báo cáo định kỳ.
3. Đánh giá khả năng đáp ứng >=500 yêu cầu đồng thời bằng kết quả đo, không khẳng định trước.
4. Đối chiếu hỗ trợ của Learner Lab trước khi tạo RDS, endpoints, alarm.
5. Lưu backup/snapshot và kiểm thử khôi phục trong giai đoạn Disaster Recovery; không báo cáo hoàn thành ở tuần 1.
6. So sánh chi phí On-Demand/Reserved theo bài toán đề tài, không mua Reserved Instance trong Lab chỉ để minh chứng.

**Tài liệu đối chiếu:** `infra/foundation-vpc-s3.yaml`, `docs/01-research-s3-eventbridge-sns-cloudformation.md`, ảnh AWS Console từ tài khoản `24110027`, bản thiết kế `docs/architecture-design.md`.
