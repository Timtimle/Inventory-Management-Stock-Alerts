# Checklist Minh Chứng Tuần 2 – Thành viên `24110027`

Lưu các ảnh chụp màn hình AWS Management Console và kết quả kiểm thử vào thư mục `evidence/week2-24110027/` (hiển thị rõ Account ID `5954-3364-4752`, Region `us-east-1`, và thời gian thực hiện `17/12/2026`):

- [x] `01-cloudformation-week2-outputs.jpg` — CloudFormation Stack `inv-alerts-week2-24110027` trạng thái `CREATE_COMPLETE` (`2026-12-17 22:14:17 UTC+0700`) và 6 Outputs (`ApiEndpointUrl`, `LambdaFunctionName`, `LambdaSecurityGroupId`, `RdsEndpoint`, `RdsPort`, `RdsSecurityGroupId`).
- [x] `02-rds-postgresql-vpc-sg.jpg` — RDS Console hiển thị `inv-alerts-dev-pg` (`PostgreSQL 16.13`, `db.t3.micro`, `20 GiB gp2`, `Encryption: Enabled`, `Multi-AZ: No`, Created `22:18 UTC+07:00`).
- [x] `02b-rds-security-group-rules.jpg` — RDS `Connectivity & security` hiển thị `Security group rules` của `inv-alerts-dev-rds-sg` (`sg-0e9be6bf2fe6f7484`) chỉ cho phép Inbound từ `LambdaSecurityGroup` (`sg-08b6b213afee0bdc0`).
- [x] `03-lambda-vpc-env.jpg` — Lambda Console của `inv-alerts-dev-api` hiển thị trigger `API Gateway`, cấu hình VPC (`inv-alerts-dev-vpc`, 2 Private Subnets `us-east-1a` & `us-east-1b`, `inv-alerts-dev-lambda-sg`).
- [x] `04-apigateway-routes.jpg` — API Gateway Console (`inv-alerts-dev-http-api`, ID `pmpd6jtl3e`) hiển thị Invoke URL `https://pmpd6jtl3e.execute-api.us-east-1.amazonaws.com`, stage `$default` và tags stack `inv-alerts-week2-24110027`.
- [x] `05-api-test-terminal.jpg` — Kết quả chạy `./scripts/05-test-week2-api.sh` trên AWS CloudShell (pass toàn bộ 8 bước: `/health` HTTP 200, `/admin/init-db` HTTP 200, `POST /products`, `POST /stock/in`, `POST /stock/out`, `HTTP 400` rollback khi xuất quá tồn, `GET /inventory`, `GET /movements`).
- [x] `06-cloudformation-week2-alerts.jpg` — CloudFormation Console hiển thị cả 3 stack tích hợp (`inv-alerts-week1-24110027`, `inv-alerts-week2-24110027`, `inv-alerts-week2-alerts-24110008` `UPDATE_COMPLETE`).
- [x] `07-sns-subscription-confirmed.jpg` — Xác nhận SNS Subscription cho `24110027@student.hcmute.edu.vn` (`arn:aws:sns:us-east-1:595433644752:inv-alerts-dev-low-stock`).
- [x] `08-low-stock-alert-email.jpg` — Email cảnh báo thực tế nhận được lúc `22:59` (`Inventory low stock`: `SKU-TEST-1797521268: Wireless Mouse | stock=4 | threshold=5`).
