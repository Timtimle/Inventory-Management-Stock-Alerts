# Inventory Management System with Stock Alerts

- **Môn học:** Điện toán Đám mây (HK1 2026–2027, Đợt 2 – HCMUTE)
- **Giảng viên hướng dẫn:** Huỳnh Xuân Phụng
- **Thành viên nhóm:**
  - `24110008` – Nguyễn Gia Bảo (Trưởng nhóm)
  - `24110027` – Mai Anh Khoa (Thành viên)

## Hồ sơ và kết quả tuần 1 (04–11/12/2026)

| Nội dung cần đối chiếu | Tài liệu / minh chứng | Trạng thái |
| --- | --- | --- |
| Báo cáo tiến độ nhóm | [BaoCaoTuan1.docx](docs/BaoCaoTuan1.docx) | Đã nộp lên repo |
| Phân công + thời lượng dự kiến | [phancongtuan1.md](docs/phancongtuan1.md) | Có phân công 8h/người; kiểm tra giờ thực tế trong worklog |
| Nghiên cứu backend, RDS, mạng – 24110008 | [02-research-backend-rds-vpc-sg.md](docs/02-research-backend-rds-vpc-sg.md) | Nghiên cứu, không phải triển khai |
| Kiến trúc + luồng nghiệp vụ – 24110008 | [architecture-design.md](docs/architecture-design.md), [sơ đồ PNG](docs/inventory-aws-native.drawio.png) | Đã thiết kế |
| Nghiên cứu S3/EventBridge/SNS/CFN – 24110027 | [01-research-s3-eventbridge-sns-cloudformation.md](docs/01-research-s3-eventbridge-sns-cloudformation.md) | Nghiên cứu |
| Hạ tầng nền tảng VPC/S3 – 24110027 | [CloudFormation](infra/foundation-vpc-s3.yaml), [ảnh triển khai](evidence/week1-24110027/) | `CREATE_COMPLETE` theo minh chứng tuần 1 |
| Minh chứng Learner Lab – 24110008 | [IAM LabRole](evidence/week1-24110008/02-iam-labrole.png) | Khảo sát console |
| Nhật ký công việc | [Bảo](docs/worklog-week1-24110008.md), [Khoa](docs/worklog-week1-24110027.md) | Giờ thực tế phải được từng người xác nhận |

**Phân biệt trạng thái:** Khoa tạo hạ tầng VPC/S3 trong AWS Academy Learner Lab của Khoa; Bảo khảo sát console bằng tài khoản riêng. Backend, RDS PostgreSQL, lịch EventBridge, SNS cảnh báo, CloudWatch alarms cho ứng dụng, các bài test tải và khôi phục **chưa được xác nhận là đã triển khai trong tuần 1**.

**Kế hoạch tích hợp:** Sang tuần 2 chọn một account AWS Lab chung cho phần triển khai; hai tài khoản cá nhân dùng để nghiên cứu tuần 1 không phải lỗi cấu hình.

---

## Cấu trúc ban đầu do 24110027 đóng góp

```text
Inventory-Management-Stock-Alerts/
├── README.md
├── .gitignore
├── docs/
│   ├── 01-research-s3-eventbridge-sns-cloudformation.md  # Nghiên cứu S3, EventBridge, SNS, CloudFormation (24110027)
│   └── worklog-week1-24110027.md                         # Worklog 8h Tuần 1 & kê khai minh bạch AI (24110027)
├── infra/
│   └── foundation-vpc-s3.yaml                            # CloudFormation IaC nền tảng (VPC Multi-AZ + S3 Versioning)
├── scripts/
│   ├── 01-check-learner-lab.sh                           # Kiểm tra Account ID, Region, AZ, LabRole
│   ├── 02-create-vpc-s3.sh                               # Tạo VPC + 4 Subnets + S3 + Tags bằng AWS CLI
│   └── 03-cleanup-week1.sh                               # Dọn dẹp tài nguyên sau buổi thực hành
└── evidence/
    └── week1-24110027/
        ├── CHECKLIST_MINH_CHUNG.md
        ├── 01-cloudformation-stack-outputs.png
        ├── 02-console-iam-labrole.png
        ├── 03-console-vpc-tags.png
        ├── 04-console-vpc-resource-map.png
        └── 05-console-s3-versioning-tags.png
```

---

## Kết quả triển khai Tuần 1 – Thành viên `24110027`

Đã triển khai thực tế trên **AWS Academy Learner Lab** (Account ID: `595433644752`, Region: `us-east-1`, sử dụng `LabRole` có sẵn, gắn đầy đủ Tag `Project=InventoryStockAlerts` và `Owner=24110027`):

| Thành phần | Giá trị thực tế đã triển khai | Ghi chú |
| :--- | :--- | :--- |
| **CloudFormation Stack** | `inv-alerts-week1-24110027` | `CREATE_COMPLETE` (`2026-12-07 09:56:30 UTC+07:00`) |
| **IAM Role (Learner Lab)** | `arn:aws:iam::595433644752:role/LabRole` | Dùng sẵn `LabRole` / `LabInstanceProfile` |
| **Custom VPC** | `vpc-0c30f052238001093` (`10.0.0.0/16`) | `inv-alerts-dev-vpc` (DNS Hostnames & Resolution Enabled) |
| **Public Subnets (2 AZ)** | `subnet-05704e78d381b1997`, `subnet-0d1b084db04579aad` | `us-east-1a` (`10.0.1.0/24`), `us-east-1b` (`10.0.2.0/24`) |
| **Private Subnets (2 AZ)** | `subnet-05f97b36b136e268d`, `subnet-0a8f72c9f74a3a075` | `us-east-1a` (`10.0.11.0/24`), `us-east-1b` (`10.0.12.0/24`) — sẵn sàng cho RDS Multi-AZ |
| **S3 Reports Bucket** | `inv-alerts-cfn-reports-dev-24110027-595433644752` | **Bucket Versioning: Enabled**, **SSE-S3**, **Block Public Access**, Lifecycle 30 ngày → `STANDARD_IA` |

### Minh chứng thực tế (`evidence/week1-24110027/`)
- [01 – CloudFormation Stack `CREATE_COMPLETE` & Outputs](evidence/week1-24110027/01-cloudformation-stack-outputs.png)
- [02 – IAM Console xác minh `LabRole` & `LabInstanceProfile`](evidence/week1-24110027/02-console-iam-labrole.png)
- [03 – VPC `inv-alerts-dev-vpc` & bảng Tags (`Project`, `Owner=24110027`)](evidence/week1-24110027/03-console-vpc-tags.png)
- [04 – VPC Resource Map (4 Subnets trên 2 AZ + Route Tables + IGW)](evidence/week1-24110027/04-console-vpc-resource-map.png)
- [05 – S3 Bucket Properties (Versioning Enabled, SSE-S3, Tags)](evidence/week1-24110027/05-console-s3-versioning-tags.png)

Chi tiết nghiên cứu và nhật ký giờ làm việc (8h Tuần 1 + kê khai AI) xem tại:
- [`docs/01-research-s3-eventbridge-sns-cloudformation.md`](docs/01-research-s3-eventbridge-sns-cloudformation.md)
- [`docs/worklog-week1-24110027.md`](docs/worklog-week1-24110027.md)
