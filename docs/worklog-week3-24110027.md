# Worklog Tuần 3 – Thành viên 24110027

- **Đề tài:** Inventory Management System with Stock Alerts
- **GVHD:** Huỳnh Xuân Phụng
- **Họ và tên sinh viên:** Mai Anh Khoa
- **MSSV:** 24110027 (Nhóm trưởng: Nguyễn Gia Bảo – `24110008`)
- **Tuần báo cáo:** Tuần 3
- **Môi trường triển khai thực tế:** AWS Academy Learner Lab — Account ID `595433644752` | Region `us-east-1` (`N. Virginia`) | Ngày hoàn tất: `25/12/2026` (`UTC+07:00`)
- **Nhánh Git:** `week3`

---

## 1. Bảng phân công và ghi nhận giờ làm việc (Tuần 3)

| STT | Nhiệm vụ được giao | Kết quả đầu ra (Deliverables) | Thời lượng | Trạng thái |
| :---: | :--- | :--- | :---: | :---: |
| 1 | Tích hợp nguồn PostgreSQL vào báo cáo & IaC mạng (`Integration`) | Cập nhật `infra/foundation-vpc-s3.yaml` xuất `PrivateRouteTableId`; viết adapter chỉ đọc `src/lambda_report/rds_report.py` tái sử dụng renderer PDF/CSV của `src/lambda_report/handler.py`; triển khai `infra/week3-reports-rds-24110027.yaml` gồm S3 Gateway Endpoint, bucket riêng có Versioning/SSE-S3/Block Public Access, Lambda `inventory-reports-rds-24110027-dev` trong VPC | 3h | Hoàn thành (Đã chạy thật trên AWS) |
| 2 | Bảo mật kết nối, xác thực API & giám sát (`Security & Monitoring`) | Cập nhật `infra/week2-rds-lambda-apigw.yaml` (`EnableWeek3=true`): HTTP API Gateway dùng `AWS_IAM` (SigV4), bỏ CORS `*`, bật throttling `10 RPS / 20 burst`; bật RDS `rds.force_ssl=1` (`in-sync`) + `RDS_CA_BUNDLE`; thêm route `POST /admin/report-reader` tạo user DB chỉ đọc `inv_report_reader`; triển khai 3 CloudWatch Alarms (`CPUUtilization`, `FreeStorageSpace`, `Errors`) | 3h | Hoàn thành (Đã chạy thật trên AWS) |
| 3 | Backup RDS, kiểm thử, minh chứng & dọn tài nguyên (`Backup, IaC & Testing`) | Chạy 23/23 unit tests offline (`tests/test_week3_rds_source_24110027.py`) và **9/9 PASS** kiểm thử SigV4/TLS trên AWS (`scripts/08-test-week3-api-24110027.py`); kiểm thử EventBridge rule 1 phút rồi đặt `DISABLED`; test lỗi có kiểm soát & phục hồi Alarm; tạo manual RDS snapshot `inv-alerts-week3-24110027-snap` (`available`, `Encrypted: true`); dừng RDS `inv-alerts-dev-pg` tiết kiệm chi phí | 2h | Hoàn thành |
| | **Tổng thực tế** | | **8h** | **Đã xác nhận hoàn thành** |

---

## 2. Kết quả triển khai & kiểm thử thực tế trên AWS (`25/12/2026`)

- **CloudFormation Stacks (`us-east-1`):**
  - `inv-alerts-week1-24110027`: cập nhật xuất `PrivateRouteTableId`.
  - `inv-alerts-week2-24110027`: thực thi Change Set `week3-hardening-20261225045147` (`InventoryRDS` không bị thay thế); `inv-alerts-dev-pg` (`db.t3.micro`, PostgreSQL `16.13`) đạt `in-sync | available` với `BackupRetentionPeriod=7` và `rds.force_ssl=1`.
  - `inv-alerts-week3-reports-24110027`: `CREATE_COMPLETE` với `ReportFunctionName=inventory-reports-rds-24110027-dev`, `ReportBucketName=inv-alerts-week3-reports-24110027-reports-h8sigwsuv31v`, `ScheduleRuleName=inv-alerts-week3-reports-24110027-Schedule-iE4GOG1FaaCN`, `ErrorsAlarmName=inventory-reports-rds-24110027-dev-errors`.
- **Kiểm thử API SigV4 & TLS (`scripts/08-test-week3-api-24110027.py`):**
  - Endpoint: `https://pmpd6jtl3e.execute-api.us-east-1.amazonaws.com`
  - Request không ký `GET /health` bị từ chối `HTTP 403` (`Forbidden`).
  - Request ký SigV4 `GET /health` trả `HTTP 200` với `tls: {"active": true, "version": "TLSv1.3", "ca_verified": true}`.
  - Tạo sản phẩm `SKU-W3-1798175753` (`20`), nhập `+10` (`30`), xuất `-26` (`4`), xuất vượt tồn `-100` nhận `HTTP 400` (`INSUFFICIENT_STOCK`, rollback giữ nguyên `4`), `GET /movements` có đủ 3 bản ghi.
  - Tạo user chỉ đọc `inv_report_reader` (`HTTP 200`, chỉ cấp `SELECT` trên `products`, `inventory`).
- **Kiểm thử Báo cáo RDS, EventBridge & CloudWatch Alarm:**
  - Chạy thủ công `inventory-reports-rds-24110027-dev` xuất cặp `.csv` / `.pdf` (`20261225T052241Z-a0a188da-2568-4ff2-8631-589a6f43079c`) và lượt phục hồi (`20261225T052421Z-1cf8c744-f1eb-44c3-81eb-f4721cedb7b6`).
  - Bật tạm EventBridge `rate(1 minute)` 1 lượt rồi chuyển về **`DISABLED`**.
  - Kích hoạt lỗi có kiểm soát `{"force_error": true}`: `inventory-reports-rds-24110027-dev-errors` chuyển sang `In alarm` quanh `05:25 UTC` (`12:25 UTC+07`) và tự phục hồi về `OK` lúc `05:26:38 UTC` (`12:26:38 UTC+07`).
- **Sao lưu & Dọn tài nguyên tiết kiệm chi phí:**
  - Manual Snapshot: `inv-alerts-week3-24110027-snap` (`Status: available`, `Encrypted: true`, `SnapshotCreateTime: 2026-12-25T05:27:34.292000+00:00`).
  - Đã dừng RDS `inv-alerts-dev-pg` (`aws rds stop-db-instance`) và xác nhận EventBridge ở trạng thái `DISABLED`.

---

## 3. Kế hoạch Tuần 4 (dự kiến)

- Kiểm thử tổng thể End-to-End (E2E) luồng dữ liệu từ API Gateway → RDS → Lambda Báo cáo → S3 và Cảnh báo SNS.
- Kiểm thử khả năng khôi phục từ RDS Snapshot (`inv-alerts-week3-24110027-snap`) và đối chiếu dữ liệu sau khôi phục.
- Hoàn thiện tài liệu tổng kết đồ án và chuẩn bị demo/bảo vệ cuối kỳ.

---

## 4. Kê khai minh bạch phần sử dụng công cụ AI

- **Phần có AI hỗ trợ:** Viết adapter đọc RDS (`src/lambda_report/rds_report.py`), template `infra/week3-reports-rds-24110027.yaml`, cập nhật tham số Tuần 3 trong `infra/week2-rds-lambda-apigw.yaml` & `src/lambda_api/handler.py`, script `scripts/07-deploy-week3-24110027.sh`, `scripts/08-test-week3-api-24110027.py`, unit tests và tổng hợp tài liệu worklog/checklist.
- **Phần sinh viên tự kiểm soát & chịu trách nhiệm:** Sinh viên trực tiếp thực hiện triển khai trên AWS Academy Learner Lab (`595433644752`), kiểm thử API SigV4/TLS, báo cáo RDS, EventBridge, CloudWatch Alarms, tạo snapshot, dừng RDS và chụp toàn bộ ảnh minh chứng.

[Checklist minh chứng Tuần 3](../evidence/week3-24110027/CHECKLIST_MINH_CHUNG.md)
