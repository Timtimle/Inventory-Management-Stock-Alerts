# Checklist minh chứng Tuần 3 — 24110027 (Mai Anh Khoa)

- **AWS Account:** `595433644752`
- **Region:** `us-east-1` (`N. Virginia`)
- **Ngày thực hiện:** `2026-12-25` (`UTC+07:00`)
- **Nhánh Git:** `week3`

## 1. Ảnh chụp màn hình & tệp mẫu (`evidence/week3-24110027/`)

| Tệp | Mốc thời gian (UTC / UTC+07) | Account / Region | Nội dung đối chiếu thực tế |
| --- | --- | --- | --- |
| [01-changeset-rds-tls-sigv4-test.jpg](01-changeset-rds-tls-sigv4-test.jpg) | `05:15 UTC` / `12:15 UTC+07` | `595433644752` · `us-east-1` | Change Set `week3-hardening-20261225045147` (`InventoryRDS` không bị replace); RDS `in-sync \| available`; chạy `scripts/08-test-week3-api-24110027.py` đạt **9/9 checks passed** (unsigned `HTTP 403`, signed `HTTP 200` với `TLSv1.3` + `ca_verified: true`, rollback `HTTP 400`). |
| [02-eventbridge-disabled-rds-snapshot.jpg](02-eventbridge-disabled-rds-snapshot.jpg) | `05:27:34 UTC` / `12:27:34 UTC+07` | `595433644752` · `us-east-1` | EventBridge rule `inv-alerts-week3-reports-24110027-Schedule-iE4GOG1FaaCN` chuyển về `DISABLED`; tạo manual RDS snapshot `inv-alerts-week3-24110027-snap` (`Encrypted: true`, trạng thái `available`). |
| [03-cloudwatch-alarms.jpg](03-cloudwatch-alarms.jpg) | `05:26:38 UTC` / `12:26:38 UTC+07` | `595433644752` · `us-east-1` | Danh sách 3 CloudWatch Alarms (`inventory-reports-rds-24110027-dev-errors`, `InventoryDbStorageAlarm`, `InventoryDbCpuAlarm`) đều ở trạng thái `OK`. |
| [04-alarm-error-recovery-graph.jpg](04-alarm-error-recovery-graph.jpg) | `05:25–05:26 UTC` / `12:25–12:26 UTC+07` | `595433644752` · `us-east-1` | Biểu đồ CloudWatch Alarm `inventory-reports-rds-24110027-dev-errors` ghi nhận vạch đỏ `In alarm` (`Errors >= 1`) khi test `{"force_error": true}` và tự phục hồi về `OK`. |
| [sample-inventory-report-rds.csv](sample-inventory-report-rds.csv) | `05:22:41 UTC` / `12:22:41 UTC+07` | S3 `inv-alerts-week3-reports-24110027-reports-h8sigwsuv31v` | File CSV mẫu (`20261225T052241Z-a0a188da-2568-4ff2-8631-589a6f43079c.csv`) đọc từ RDS (`SKU-TEST-1797521268`, `SKU-W3-1798175753`). |
| [sample-inventory-report-rds.pdf](sample-inventory-report-rds.pdf) | `05:22:41 UTC` / `12:22:41 UTC+07` | S3 `inv-alerts-week3-reports-24110027-reports-h8sigwsuv31v` | File PDF mẫu (`20261225T052241Z-a0a188da-2568-4ff2-8631-589a6f43079c.pdf`) đồng bộ nội dung với CSV. |
