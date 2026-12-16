# Checklist Minh Chứng Tuần 2 – Thành viên `24110027`

Lưu các ảnh chụp màn hình AWS Management Console và kết quả kiểm thử vào thư mục `evidence/week2-24110027/` (hiển thị rõ Account ID `5954-3364-4752`, Region `us-east-1`, và thời gian thực hiện):

- [ ] `01-cloudformation-week2-outputs.png` — CloudFormation Stack `inv-alerts-week2-24110027` trạng thái `CREATE_COMPLETE` và bảng Outputs (`RdsEndpoint`, `ApiEndpointUrl`, `LambdaFunctionName`).
- [ ] `02-rds-postgresql-vpc-sg.png` — RDS Console hiển thị instance `inv-alerts-dev-pg` (`PostgreSQL`, `Available`, nằm trong `inv-alerts-dev-vpc` Private Subnets, `Publicly accessible: No`, `Encrypted: Yes`, Security Group `inv-alerts-dev-rds-sg`).
- [ ] `03-lambda-vpc-env.png` — Lambda Console của `inv-alerts-dev-api` hiển thị cấu hình VPC (`inv-alerts-dev-vpc`, 2 Private Subnets, `inv-alerts-dev-lambda-sg`), `LabRole` và Environment Variables (`DB_HOST`, `DB_NAME`, `DB_PORT`).
- [ ] `04-apigateway-routes.png` — API Gateway Console (`inv-alerts-dev-http-api`) hiển thị Invoke URL và integration tới `inv-alerts-dev-api`.
- [ ] `05-api-test-terminal.png` — Kết quả chạy `./scripts/05-test-week2-api.sh` (test `/health`, `/admin/init-db`, `POST /products`, `POST /stock/in`, `POST /stock/out`, và rollback khi xuất quá tồn kho).
