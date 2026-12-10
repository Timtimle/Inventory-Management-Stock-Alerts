# Nghiên cứu backend, PostgreSQL và mạng – Tuần 1

**Đề tài:** Inventory Management System with Stock Alerts  
**Phụ trách:** Nguyễn Gia Bảo (24110008)  
**Nội dung:** Nghiên cứu phương án backend, thiết kế cơ sở dữ liệu PostgreSQL và cấu hình mạng AWS.

## 1. Lựa chọn backend

Hệ thống cần xử lý danh mục sản phẩm, nhập/xuất kho, xem số lượng còn và cung cấp dữ liệu cho các chức năng cảnh báo, báo cáo.

| Tiêu chí | API Gateway + Lambda | Elastic Beanstalk |
| --- | --- | --- |
| Vận hành | Không duy trì máy chủ API thường trực | Vận hành ứng dụng trên EC2 |
| Khả năng phân tách | Thuận tiện tách API, cảnh báo và báo cáo theo hàm | Thuận tiện giữ một dịch vụ API chạy dài hạn |
| Kết nối RDS | Cần quản lý connection pooling, concurrency và mạng VPC | Cần quản lý tài nguyên EC2, cấu hình kết nối |
| Kiểm thử tải | Theo dõi concurrency, throttling và thời gian phản hồi | Đánh giá khả năng mở rộng và tài nguyên EC2 |

**Phương án backend:** Sử dụng Amazon API Gateway kết hợp AWS Lambda để xây dựng các API quản lý sản phẩm, nhập xuất kho và truy vấn tồn kho. Các tác vụ kiểm tra tồn kho thấp và tổng hợp báo cáo được tách thành các Lambda xử lý theo lịch. Phương án này thuận tiện tích hợp với Amazon RDS PostgreSQL, EventBridge và SNS.

## 2. Cơ sở dữ liệu RDS PostgreSQL

Cấu trúc cơ sở dữ liệu dự kiến gồm các bảng sau:

| Bảng | Trường hoặc trách nhiệm |
| --- | --- |
| `products` | `id`, `sku` (unique), `name`, `reorder_threshold`, `is_active` |
| `inventory` | `product_id`, `quantity_on_hand`, `updated_at` |
| `stock_transactions` | `product_id`, `type` (IN/OUT), `quantity`, `created_at` |
| `stock_alerts` | `product_id`, `quantity`, `sent_at`, `status` |

Các thao tác nhập và xuất kho sử dụng transaction để kiểm tra số lượng, cập nhật tồn kho và ghi lịch sử giao dịch. Bản ghi tồn kho được khóa trong quá trình cập nhật nhằm hạn chế sai lệch khi có nhiều yêu cầu đồng thời. Dữ liệu sản phẩm được đánh index theo SKU.

RDS PostgreSQL được bố trí trong private subnets, giới hạn kết nối qua Security Groups và sử dụng cơ chế sao lưu tự động. CloudWatch được dùng để theo dõi CPUUtilization và FreeStorageSpace.

## 3. VPC, Subnets, Security Groups

Theo template `infra/foundation-vpc-s3.yaml`, thành viên Mai Anh Khoa đã triển khai trên AWS Academy Learner Lab: VPC `10.0.0.0/16`, hai public subnets, hai private subnets trên 2 AZ, route tables và internet gateway. Xem ảnh `evidence/week1-24110027/` và trạng thái CloudFormation `CREATE_COMPLETE`.

Cấu hình mạng đề xuất:
- Backend Lambda cần truy cập RDS trong VPC; RDS chỉ cho phép **TCP 5432 từ security group của backend**, không mở `0.0.0.0/0`.
- Các Lambda trong private subnets sử dụng VPC endpoints hoặc NAT Gateway khi cần kết nối đến dịch vụ AWS bên ngoài VPC, tùy cấu hình và giới hạn của Learner Lab.
- Không ghi mật khẩu CSDL hoặc token AWS trong GitHub.
- Trong tuần 1, các thành viên sử dụng tài khoản AWS Academy Learner Lab cá nhân để thực hiện các nội dung được phân công. Hạ tầng VPC và S3 được triển khai trên môi trường của thành viên Mai Anh Khoa. Nhóm sẽ thống nhất môi trường AWS sử dụng cho giai đoạn tích hợp backend và cơ sở dữ liệu ở tuần tiếp theo.

## 4. Kế hoạch triển khai

1. Sử dụng PostgreSQL để bảo đảm tính nhất quán dữ liệu tồn kho.
2. Tách API nghiệp vụ, xử lý cảnh báo và tạo báo cáo thành các thành phần độc lập.
3. Kiểm thử hệ thống với 10.000 SKU và tối thiểu 500 yêu cầu API đồng thời; ghi nhận throughput, p95 latency và tỷ lệ lỗi.
4. Kiểm tra quyền và giới hạn dịch vụ trên AWS Academy Learner Lab trước khi triển khai.
5. Cấu hình sao lưu RDS, thực hiện kiểm thử khôi phục và đánh giá RTO/RPO.
6. Phân tích chi phí giữa các phương án On-Demand và Reserved Instance.

**Tài liệu đối chiếu:** `infra/foundation-vpc-s3.yaml`, `docs/01-research-s3-eventbridge-sns-cloudformation.md`, ảnh AWS Console từ tài khoản `24110027`, bản thiết kế `docs/architecture-design.md`.
