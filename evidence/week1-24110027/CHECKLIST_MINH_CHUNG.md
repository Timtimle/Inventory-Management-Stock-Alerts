# Checklist Chụp Minh Chứng & Chạy Thực Tế trên AWS Learner Lab (Tuần 1)

- **Sinh viên thực hiện:** Mai Anh Khoa – **MSSV: 24110027**
- **Quy định minh chứng của GVHD:** Ảnh chụp Console/CLI **bắt buộc hiển thị rõ `Account ID`, `Region` (`us-east-1` hoặc `us-west-2`) và `Thời gian`**.

---

## Bước 1: Mở AWS Learner Lab và AWS CloudShell (không cần cài AWS CLI trên máy)

1. Đăng nhập **AWS Academy → Learner Lab** → bấm **Start Lab** và đợi biểu tượng **AWS** chuyển màu xanh.
2. Bấm vào chữ **AWS** để mở **AWS Management Console**.
3. Kiểm tra góc trên bên phải đảm bảo đang chọn Region **N. Virginia (`us-east-1`)** (hoặc `us-west-2`).
4. Bấm vào biểu tượng **AWS CloudShell (`>_`)** trên thanh công cụ trên cùng.
5. Tải 3 file script lên CloudShell (*Actions → Upload file*):
   - `01-check-learner-lab.sh`
   - `02-create-vpc-s3.sh`
   - `03-cleanup-week1.sh`
   *(Hoặc `git clone <URL-repo-nhóm>` ngay trong CloudShell để lấy sẵn toàn bộ thư mục).*

---

## Bước 2: Chạy script kiểm tra & khởi tạo tài nguyên

```bash
# Đảm bảo đúng định dạng dòng Linux và cấp quyền thực thi
sed -i 's/\r$//' *.sh
chmod +x 01-check-learner-lab.sh 02-create-vpc-s3.sh 03-cleanup-week1.sh

# 1) Kiểm tra Account ID, Region, Availability Zones và LabRole
export AWS_REGION=us-east-1
./01-check-learner-lab.sh

# 2) Tạo Custom VPC (2 Public + 2 Private Subnets, IGW, Route Tables) + S3 Bucket (Versioning, SSE-S3) + Tags
./02-create-vpc-s3.sh
```

*(Tùy chọn — kiểm chứng thêm CloudFormation IaC template):*
```bash
aws cloudformation validate-template --template-body file://infra/foundation-vpc-s3.yaml
```

---

## Bước 3: Danh sách 6 ảnh minh chứng cần lưu vào thư mục `evidence/`

Đặt tên ảnh gọn gàng theo mẫu bên dưới và lưu ngay trong thư mục `evidence/`:

| STT | Tên tệp ảnh gợi ý | Nội dung bắt buộc phải thấy trong ảnh |
| :---: | :--- | :--- |
| 1 | `01-cli-check-learner-lab.png` | Output terminal chạy `./01-check-learner-lab.sh` hiện rõ **Timestamp UTC/VN, Account ID, Region (`us-east-1`), danh sách AZ và LabRole ARN**. |
| 2 | `02-cli-create-vpc-s3-output.png` | Output terminal chạy `./02-create-vpc-s3.sh` hiện rõ **VPC ID, 4 Subnet IDs, S3 Bucket Name, Versioning=Enabled và bảng Tags (`Project`, `Owner=24110027`)**. |
| 3 | `03-console-vpc-tags.png` | Giao diện **VPC Console → Your VPCs** chọn `inv-alerts-dev-vpc` → mở tab **Tags** (thấy góc trên phải có **Account ID + Region** và đồng hồ hệ thống). |
| 4 | `04-console-subnets.png` | Giao diện **VPC Console → Subnets** lọc theo `inv-alerts-dev-vpc` hiện đủ **4 Subnets trên 2 AZ (`us-east-1a`, `us-east-1b`)**. |
| 5 | `05-console-s3-versioning-tags.png` | Giao diện **S3 Console → chọn bucket `inv-alerts-reports-dev-24110027-...` → tab Properties** hiện rõ **Bucket Versioning: Enabled**, **Default encryption (SSE-S3)** và **Tags (`Project=InventoryStockAlerts`, `Owner=24110027`)**. |
| 6 | `06-cli-cleanup-week1.png` | Output terminal chạy `./03-cleanup-week1.sh` sau khi chụp xong ảnh 1–5, xác nhận đã xóa sạch tài nguyên cuối buổi để bảo toàn credit Learner Lab. |

---

## Bước 4: Đẩy minh chứng & mã nguồn lên GitHub của nhóm

```bash
# Tại thư mục repo GitHub của nhóm trên máy cá nhân
git checkout -b feat/week1-24110027-foundation
git add docs/ scripts/ infra/ evidence/ WORKLOG_WEEK1_24110027.md README.md
git commit -m "Week 1 (24110027): research S3/EventBridge/SNS/CFN, CLI scripts VPC+S3, IaC template & evidence"
git push -u origin feat/week1-24110027-foundation
```
