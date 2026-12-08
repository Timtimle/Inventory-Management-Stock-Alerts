# Worklog Tuần 1 – Thành viên 24110027

- **Đề tài:** Inventory management system with stock alerts
- **GVHD:** Huỳnh Xuân Phụng
- **Họ và tên sinh viên:** Mai Anh Khoa
- **MSSV:** 24110027 (Thành viên nhóm cùng trưởng nhóm `24110008`)
- **Tuần báo cáo:** Tuần 1 (Hạn nộp: `11/12/2026`)
- **Môi trường đã triển khai thực tế:** AWS Academy Learner Lab — Account ID `595433644752` | Region `us-east-1` (`N. Virginia`) | Thời điểm hoàn tất: `07/12/2026 09:56 (UTC+07:00)`

---

## 1. Bảng phân công và ghi nhận giờ làm việc (Tuần 1)

| STT | Nhiệm vụ được giao | Kết quả đầu ra (Deliverables) | Thời lượng | Trạng thái |
| :---: | :--- | :--- | :---: | :---: |
| 1 | Nghiên cứu S3, EventBridge, SNS, CloudFormation | Tài liệu nghiên cứu chi tiết gắn vào đề tài quản lý tồn kho & cảnh báo, đối chiếu 4 yêu cầu nâng cao và giới hạn Learner Lab: `docs/01-research-s3-eventbridge-sns-cloudformation.md` + template IaC `infra/foundation-vpc-s3.yaml` | 3h | Hoàn thành |
| 2 | Kiểm tra AWS Learner Lab, Region, LabRole; tạo VPC và S3 bằng CLI/script, gắn tag | Kiểm tra thực tế Account `595433644752`, Region `us-east-1`, `LabRole` & `LabInstanceProfile`; triển khai thành công CloudFormation Stack `inv-alerts-week1-24110027` (`CREATE_COMPLETE`) tạo Custom VPC 2 AZ (4 Subnets + IGW + Route Tables) và S3 Bucket bật Versioning + SSE-S3 + gắn đủ Tag `Project`/`Owner=24110027`; kèm bộ CLI scripts `scripts/01..03*.sh` | 4h | Hoàn thành (đã chạy thật trên AWS Learner Lab) |
| 3 | Chụp minh chứng và cập nhật GitHub | Lưu đủ **5 ảnh chụp minh chứng thực tế** trên AWS Console (hiện rõ Account ID `5954-3364-4752`, Region `us-east-1`, người dùng `24110027` và thời gian) trong `evidence/`; đóng gói cấu trúc thư mục chuẩn sẵn sàng đẩy lên GitHub nhóm | 1h | Đã chụp đủ 5 ảnh, sẵn sàng push GitHub |
| | **Tổng cộng** | | **8h** | |

---

## 2. Thông số tài nguyên đã triển khai thực tế trên AWS Learner Lab

- **AWS Account ID:** `595433644752` (`voclabs/user5735790=24110027@student.hcmute.edu.vn`)
- **AWS Region:** `us-east-1` (US East – N. Virginia)
- **IAM Role sử dụng (có sẵn, không tạo mới):**
  - `LabRole`: `arn:aws:iam::595433644752:role/LabRole`
  - `LabInstanceProfile`: `arn:aws:iam::595433644752:instance-profile/LabInstanceProfile`
- **CloudFormation Stack:** `inv-alerts-week1-24110027` — Trạng thái: **`CREATE_COMPLETE`** (`2026-12-07 09:56:30 UTC+07:00`)
- **VPC:** `vpc-0c30f052238001093` (`inv-alerts-dev-vpc`, CIDR `10.0.0.0/16`, DNS Hostnames & Resolution Enabled)
- **Public Subnets (2 AZ):** `subnet-05704e78d381b1997` (`us-east-1a`, `10.0.1.0/24`), `subnet-0d1b084db04579aad` (`us-east-1b`, `10.0.2.0/24`)
- **Private Subnets (2 AZ – sẵn sàng cho RDS Multi-AZ):** `subnet-05f97b36b136e268d` (`us-east-1a`, `10.0.11.0/24`), `subnet-0a8f72c9f74a3a075` (`us-east-1b`, `10.0.12.0/24`)
- **S3 Reports Bucket:** `inv-alerts-cfn-reports-dev-24110027-595433644752` (`Bucket Versioning: Enabled`, `Encryption: SSE-S3`, `Block Public Access: Enabled`, `Lifecycle Rule: ArchiveOldWeeklyReports`)
- **Tags chuẩn trên tất cả tài nguyên:** `Project=InventoryStockAlerts`, `Owner=24110027`, `Environment=dev`
- **Ghi chú chi phí:** Các tài nguyên Tuần 1 (VPC, Subnets, Route Tables, IGW, S3 Bucket rỗng) đều thuộc nhóm **$0.00/giờ**, không phát sinh chi phí theo giờ.

---

## 3. Danh mục 5 ảnh minh chứng đã lưu trong `evidence/`

1. `evidence/01-cloudformation-stack-outputs.png` — Stack `inv-alerts-week1-24110027` (`CREATE_COMPLETE`, timestamp `2026-12-07 09:55:58 UTC+0700`) và 5 Outputs.
2. `evidence/02-console-iam-labrole.png` — Xác minh `LabRole` & `LabInstanceProfile` trên IAM Console (Account `5954-3364-4752`, `24110027`, `Dec 07, 2026 09:39 UTC+07:00`).
3. `evidence/03-console-vpc-tags.png` — Chi tiết VPC `vpc-0c30f052238001093` (`10.0.0.0/16`) và tab Tags (`Project=InventoryStockAlerts`, `Owner=24110027`, `Environment=dev`).
4. `evidence/04-console-vpc-resource-map.png` — Sơ đồ Resource Map của VPC gồm 4 Subnets trên 2 AZ (`us-east-1a`, `us-east-1b`), Public/Private Route Tables và Internet Gateway (`inv-alerts-dev-igw`).
5. `evidence/05-console-s3-versioning-tags.png` — Trang Properties của S3 Bucket `inv-alerts-cfn-reports-dev-24110027-595433644752` hiển thị rõ Region `us-east-1`, ngày tạo `Dec 7, 2026 09:56:05 UTC+07:00`, **Bucket Versioning: Enabled**, **SSE-S3** và 4 Tags chuẩn.

---

## 4. Kê khai minh bạch phần sử dụng công cụ AI (theo quy định đề tài)

Theo yêu cầu chung của môn học (*"State clearly which parts were AI-assisted; students must be able to explain every configuration/piece of code at the oral examination"*):
- **Phần có AI hỗ trợ:** Hỗ trợ tổng hợp tài liệu nghiên cứu 4 dịch vụ AWS (S3, EventBridge, SNS, CloudFormation), sinh mã mẫu CloudFormation (`infra/foundation-vpc-s3.yaml`) cùng các script AWS CLI (`scripts/01..03*.sh`), và hỗ trợ thao tác kiểm tra/triển khai template lên tài khoản AWS Learner Lab dưới sự giám sát trực tiếp của sinh viên.
- **Phần sinh viên tự kiểm soát & chịu trách nhiệm:** Sinh viên tự đăng nhập tài khoản AWS Academy Learner Lab cá nhân (`24110027@student.hcmute.edu.vn`), tự kiểm tra toàn bộ tài nguyên đã triển khai (`vpc-0c30f052238001093`, 4 subnets, S3 bucket, tags, `LabRole`), lưu trữ minh chứng và chịu trách nhiệm giải trình mọi cấu hình, thông số kỹ thuật khi bảo vệ vấn đáp.

---

## 5. Kế hoạch phối hợp sang Tuần 2

- Bàn giao toàn bộ ID tài nguyên Tuần 1 ở mục 2 cho trưởng nhóm `24110008` để triển khai **RDS PostgreSQL** vào 2 Private Subnets và kết nối Backend (Lambda / Elastic Beanstalk).
- Thành viên `24110027` tiếp tục triển khai trên AWS Learner Lab: **SNS Topics** (cảnh báo tồn kho thấp & CloudWatch Alarms), **EventBridge Rules** chạy theo lịch và luồng xuất báo cáo CSV/PDF lưu vào S3 Bucket đã dựng.
