# Worklog Tuần 2 – Thành viên 24110027

- **Đề tài:** Inventory Management System with Stock Alerts
- **GVHD:** Huỳnh Xuân Phụng
- **Họ và tên sinh viên:** Mai Anh Khoa
- **MSSV:** 24110027 (Nhóm trưởng: Nguyễn Gia Bảo – `24110008`)
- **Tuần báo cáo:** Tuần 2 (Hạn nộp: `18/12/2026`)
- **Môi trường đã triển khai thực tế:** AWS Academy Learner Lab — Account ID `595433644752` | Region `us-east-1` (`N. Virginia`) | Thời điểm hoàn tất: `17/12/2026 22:59 (UTC+07:00)`
- **Nhánh Git:** `week2`

---

## 1. Bảng phân công và ghi nhận giờ làm việc (Tuần 2)

| STT | Nhiệm vụ được giao | Kết quả đầu ra (Deliverables) | Thời lượng | Trạng thái |
| :---: | :--- | :--- | :---: | :---: |
| 1 | Triển khai RDS PostgreSQL trên VPC tuần 1 | Deploy `inv-alerts-dev-pg` (`PostgreSQL 16.13`, `db.t3.micro`, `20 GiB gp2`, `Encryption: Enabled`, `PubliclyAccessible: false`) trong Private Subnets (`vpc-0c30f052238001093`), `RdsSecurityGroup` (`sg-0e9be6bf2fe6f7484`) chỉ mở TCP `5432` từ `LambdaSecurityGroup` (`sg-08b6b213afee0bdc0`); khởi tạo `db/schema.sql` thành công | 3h | Hoàn thành (Đã chạy thật trên AWS) |
| 2 | Triển khai Lambda, API Gateway và kết nối RDS | Deploy `InventoryApiLambda` (`inv-alerts-dev-api`, Python 3.12, `LabRole`, gắn Private Subnets) và `InventoryHttpApi` (`inv-alerts-dev-http-api`, Endpoint `https://pmpd6jtl3e.execute-api.us-east-1.amazonaws.com`); tích hợp thêm stack cảnh báo `inv-alerts-week2-alerts-24110008` (`inv-alerts-dev-low-stock`, SNS + EventBridge) | 3h | Hoàn thành (Đã chạy thật trên AWS) |
| 3 | Kiểm thử trên AWS, chụp minh chứng và cập nhật CloudFormation | Chạy `./scripts/04-deploy-week2.sh`, `./scripts/05-test-week2-api.sh` (pass 8/8 bước, bao gồm `HTTP 400` rollback) và `./scripts/06-deploy-week2-alerts.sh` (nhận email cảnh báo thật về `24110027@student.hcmute.edu.vn`); lưu 9 ảnh minh chứng vào `evidence/week2-24110027/` | 2h | Hoàn thành |
| | **Tổng thực tế** | | **8h** | **Đã xác nhận hoàn thành** |

---

## 2. Cấu trúc tài nguyên Tuần 2 (`infra/week2-rds-lambda-apigw.yaml`)

- **Kế thừa từ Tuần 1 (`inv-alerts-week1-24110027`):**
  - VPC: `vpc-0c30f052238001093` (`10.0.0.0/16`)
  - Private Subnets: `subnet-05f97b36b136e268d` (`us-east-1a`), `subnet-0a8f72c9f74a3a075` (`us-east-1b`)
  - S3 Bucket lưu artifact Lambda zip: `inv-alerts-cfn-reports-dev-24110027-595433644752`
  - IAM Role: `LabRole` (`arn:aws:iam::595433644752:role/LabRole`, không tạo IAM Role mới)
- **Tài nguyên mới Tuần 2:**
  - `LambdaSecurityGroup` & `RdsSecurityGroup` (chỉ cho phép TCP `5432` từ `LambdaSecurityGroup`)
  - `RdsSubnetGroup` (`inv-alerts-dev-rds-subnet-group`)
  - `InventoryRDS` (`inv-alerts-dev-pg`, PostgreSQL 16, `db.t3.micro`, `20 GiB gp2`, `StorageEncrypted: true`, `PubliclyAccessible: false`)
  - `InventoryApiLambda` (`inv-alerts-dev-api`, Python 3.12, gắn VPC Private Subnets + `LambdaSecurityGroup`)
  - `InventoryHttpApi` (`inv-alerts-dev-http-api`, HTTP API Gateway v2 tích hợp Lambda Proxy `2.0`)
  - Tags chuẩn trên mọi tài nguyên: `Project=InventoryStockAlerts`, `Owner=24110027`, `Environment=dev`, `Week=Week2`

---

## 3. Kết quả triển khai & kiểm thử thực tế trên AWS (17/12/2026)

- **Stack Backend Tuần 2 (`inv-alerts-week2-24110027`):** `CREATE_COMPLETE` lúc `22:14:17 (UTC+07:00)`
  - `ApiEndpointUrl`: `https://pmpd6jtl3e.execute-api.us-east-1.amazonaws.com`
  - `RdsEndpoint`: `inv-alerts-dev-pg.cacaqtvofepf.us-east-1.rds.amazonaws.com:5432`
  - `LambdaFunctionName`: `inv-alerts-dev-api` (`LambdaSecurityGroupId`: `sg-08b6b213afee0bdc0`, `RdsSecurityGroupId`: `sg-0e9be6bf2fe6f7484`)
- **Kiểm thử API (`./scripts/05-test-week2-api.sh`):**
  - `GET /health` -> `HTTP 200` (`{"status": "ok", "db": "connected"}`)
  - `POST /admin/init-db` -> `HTTP 200` (khởi tạo bảng từ `db/schema.sql`)
  - `POST /products` (`SKU-TEST-1797521268`, tồn đầu `20`, ngưỡng `5`) -> `product_id = 1`
  - `POST /stock/in` (`+10`) -> `30` (`HTTP 200`); `POST /stock/out` (`-26`) -> `4` (`HTTP 200`, `low_stock: true`)
  - `POST /stock/out` (`-100` vượt tồn) -> `HTTP 400` (`INSUFFICIENT_STOCK`, `Transaction rolled back`, giữ nguyên `4`)
  - `GET /inventory` & `GET /movements?product_id=1` -> `HTTP 200`
- **Kiểm thử tích hợp cảnh báo (`inv-alerts-week2-alerts-24110008`):** `UPDATE_COMPLETE` lúc `22:55:57 (UTC+07:00)`
  - Gọi `inv-alerts-dev-low-stock` trả về `{"low_stock_count": 1, "alert_sent": true, "dry_run": false}` (`StatusCode: 200`).
  - Email `Inventory low stock` gửi về `24110027@student.hcmute.edu.vn` lúc `22:59`: `SKU-TEST-1797521268: Wireless Mouse | stock=4 | threshold=5`.
  - Sau khi hoàn tất chụp minh chứng, đã tạm dừng RDS (`Stop temporarily`) và xóa stack cảnh báo để tiết kiệm credit Learner Lab.

---

## 4. Kê khai minh bạch phần sử dụng công cụ AI

- **Phần có AI hỗ trợ:** Sinh template CloudFormation Tuần 2 (`infra/week2-rds-lambda-apigw.yaml`), mã nguồn Lambda API (`src/lambda_api/handler.py`), schema PostgreSQL (`db/schema.sql`) và bộ script triển khai/kiểm thử (`scripts/04..05*.sh`).
- **Phần sinh viên tự kiểm soát & chịu trách nhiệm:** Sinh viên tự rà soát cấu hình mạng/bảo mật (Security Group, Private Subnets, transaction rollback), tự triển khai lên AWS Academy Learner Lab, kiểm thử API thực tế, chụp minh chứng và chịu trách nhiệm giải trình khi bảo vệ.
