# Worklog Tuần 2 – Thành viên 24110027

- **Đề tài:** Inventory Management System with Stock Alerts
- **GVHD:** Huỳnh Xuân Phụng
- **Họ và tên sinh viên:** Mai Anh Khoa
- **MSSV:** 24110027 (Nhóm trưởng: Nguyễn Gia Bảo – `24110008`)
- **Tuần báo cáo:** Tuần 2 (Hạn nộp: `18/12/2026`)
- **Nhánh Git:** `week2`

---

## 1. Bảng phân công và ghi nhận giờ làm việc (Tuần 2)

| STT | Nhiệm vụ được giao | Kết quả đầu ra (Deliverables) | Thời lượng | Trạng thái |
| :---: | :--- | :--- | :---: | :---: |
| 1 | Triển khai RDS PostgreSQL trên VPC tuần 1 | Cấu hình `DBSubnetGroup` dùng 2 Private Subnets (`us-east-1a`, `us-east-1b`) từ VPC Tuần 1 (`vpc-0c30f052238001093`), `RdsSecurityGroup` chỉ mở TCP `5432` từ `LambdaSecurityGroup`, bật mã hóa `StorageEncrypted: true` và `PubliclyAccessible: false`; kèm `db/schema.sql` (`products`, `inventory`, `stock_movements`) | 3h | Hoàn thành IaC & Schema (chờ chạy thực tế trên AWS Learner Lab) |
| 2 | Triển khai Lambda, API Gateway và kết nối RDS | Code Lambda API (`src/lambda_api/handler.py`, dùng `pg8000` kết nối RDS trong VPC, tái sử dụng `LabRole`), tích hợp HTTP API Gateway (`$default` route, CORS) với các endpoint `/health`, `/admin/init-db`, `/products`, `/stock/in`, `/stock/out` (có transaction & rollback khi xuất quá tồn), `/inventory`, `/movements` | 3h | Hoàn thành Code & IaC (chờ deploy trên AWS Learner Lab) |
| 3 | Kiểm thử trên AWS, chụp minh chứng và cập nhật CloudFormation | Cập nhật CloudFormation `infra/week2-rds-lambda-apigw.yaml`, bộ script tự động `scripts/04-deploy-week2.sh` & `scripts/05-test-week2-api.sh`, và checklist minh chứng `evidence/week2-24110027/CHECKLIST_MINH_CHUNG.md` | 2h | Đã cập nhật CloudFormation & scripts (chờ chạy & chụp minh chứng AWS Console) |
| | **Tổng cộng (dự kiến)** | | **8h** | |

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

## 3. Hướng dẫn triển khai & kiểm thử nhanh trên AWS CloudShell

```bash
export AWS_REGION=us-east-1
export DB_PASSWORD='YourStrongPassword123'
chmod +x scripts/04-deploy-week2.sh scripts/05-test-week2-api.sh
./scripts/04-deploy-week2.sh
```

Sau khi stack `inv-alerts-week2-24110027` đạt `CREATE_COMPLETE`, chạy script kiểm thử:

```bash
API_URL="<giá-trị-ApiEndpointUrl>" ./scripts/05-test-week2-api.sh
```

---

## 4. Kê khai minh bạch phần sử dụng công cụ AI

- **Phần có AI hỗ trợ:** Sinh template CloudFormation Tuần 2 (`infra/week2-rds-lambda-apigw.yaml`), mã nguồn Lambda API (`src/lambda_api/handler.py`), schema PostgreSQL (`db/schema.sql`) và bộ script triển khai/kiểm thử (`scripts/04..05*.sh`).
- **Phần sinh viên tự kiểm soát & chịu trách nhiệm:** Sinh viên tự rà soát cấu hình mạng/bảo mật (Security Group, Private Subnets, transaction rollback), tự triển khai lên AWS Academy Learner Lab, kiểm thử API thực tế, chụp minh chứng và chịu trách nhiệm giải trình khi bảo vệ.
