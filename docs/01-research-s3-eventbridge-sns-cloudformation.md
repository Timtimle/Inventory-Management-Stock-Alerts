# Nghiên cứu Dịch vụ AWS – Tuần 1 (S3, EventBridge, SNS, CloudFormation)

- **Đề tài:** Inventory management system with stock alerts *(Hệ thống quản lý nhập/xuất kho có cảnh báo tồn kho thấp và báo cáo định kỳ)*
- **Giảng viên hướng dẫn:** Huỳnh Xuân Phụng
- **Sinh viên thực hiện:** Mai Anh Khoa – **MSSV: 24110027** (Thành viên)
- **Thời lượng phân công:** 3 giờ (Tuần 1)
- **Môi trường triển khai:** AWS Academy Learner Lab (`us-east-1`, sử dụng sẵn `LabRole` / `LabInstanceProfile`)

---

## 1. Tổng quan vai trò 4 dịch vụ trong đề tài

Trong kiến trúc tổng thể của **Inventory management system with stock alerts** (gồm Backend trên Elastic Beanstalk/Lambda và cơ sở dữ liệu RDS PostgreSQL do trưởng nhóm `24110008` phụ trách nghiên cứu), 4 dịch vụ do thành viên `24110027` đảm nhận đóng vai trò **lưu trữ báo cáo, lập lịch tự động, phát cảnh báo và chuẩn hóa hạ tầng bằng mã (IaC)**:

| Dịch vụ AWS | Vai trò trong đề tài | Đáp ứng yêu cầu nâng cao đợt này |
| :--- | :--- | :--- |
| **Amazon S3** | Lưu trữ các file báo cáo tồn kho định kỳ hằng tuần (PDF/CSV) và các bản sao lưu cấu hình/dữ liệu tĩnh. | Bật **S3 Versioning** phục vụ khôi phục thảm họa (DR) cho kho lưu trữ báo cáo; thiết lập **Lifecycle Rules** tối ưu chi phí. |
| **Amazon EventBridge** | Kích hoạt hàm Lambda định kỳ theo lịch (*cron/rate*) để kiểm tra mức tồn kho thấp và xuất báo cáo tổng hợp hằng tuần. | Tách rời hoàn toàn lịch chạy khỏi backend (loose coupling), dễ mở rộng sang sự kiện theo thời gian thực khi có nhập/xuất kho. |
| **Amazon SNS** | Gửi thông báo cảnh báo tức thì qua Email (hoặc SMS/Webhook) tới quản lý kho khi mặt hàng (SKU) xuống dưới ngưỡng tối thiểu. | Làm kênh nhận tập trung cho **CloudWatch Alarms** (RDS CPU, Free Storage, Replication Lag, Lambda Error Rate). |
| **AWS CloudFormation** | Định nghĩa toàn bộ hạ tầng (VPC, Subnet, S3, SNS, EventBridge, RDS, Lambda…) dưới dạng file YAML tái lập được. | Hỗ trợ tham số hóa theo môi trường (`dev` / `prod`), gắn tag đồng bộ `Project`/`Owner`, dễ xóa sạch sau mỗi buổi chạy để tiết kiệm credit. |

---

## 2. Nghiên cứu chi tiết từng dịch vụ

### 2.1. Amazon S3 (Simple Storage Service)

**Khái niệm & đặc điểm cốt lõi:**
- Là dịch vụ lưu trữ đối tượng (*Object Storage*) có độ bền **99,999999999% (11 số 9)** nhờ tự động nhân bản trên tối thiểu 3 Availability Zones trong cùng một Region.
- Tên **Bucket** là duy nhất trên toàn cầu (gợi ý đặt kèm Account ID và môi trường, ví dụ: `inv-alerts-reports-dev-<ACCOUNT_ID>`).

**Thiết kế áp dụng cho đề tài:**
1. **Cấu trúc thư mục logic (Prefix):**
   - `reports/weekly/YYYY/MM/inventory-report-YYYY-MM-DD.csv`
   - `reports/weekly/YYYY/MM/inventory-report-YYYY-MM-DD.pdf`
   - `dr-drills/` (lưu log/bằng chứng diễn tập khôi phục Disaster Recovery)
2. **Bảo mật bắt buộc:**
   - Bật **Block all public access** (không để lộ dữ liệu tồn kho ra Internet).
   - Bật mã hóa lưu trữ mặc định **SSE-S3 (AES-256)** để đảm bảo *Encryption at rest*.
   - Nếu cần tải báo cáo từ ứng dụng web, sử dụng **Presigned URL** có thời hạn ngắn thay vì mở public bucket.
3. **Disaster Recovery & Tối ưu chi phí:**
   - Bật **S3 Versioning** (đáp ứng yêu cầu nâng cao số 2): bảo vệ tệp báo cáo khỏi xóa nhầm hoặc ghi đè lỗi, cho phép khôi phục phiên bản trước đó.
   - Gắn **S3 Lifecycle Rule**: tự động chuyển báo cáo cũ quá 30 ngày sang `STANDARD_IA` hoặc xóa các phiên bản noncurrent quá 90 ngày nhằm tránh phát sinh chi phí không cần thiết trên Learner Lab.

---

### 2.2. Amazon EventBridge

**Khái niệm & đặc điểm cốt lõi:**
- Là dịch vụ điều phối sự kiện phi máy chủ (*serverless event bus*), kế thừa và mở rộng từ CloudWatch Events.
- Cho phép kết nối các nguồn sự kiện (lịch định kỳ, dịch vụ AWS hoặc sự kiện từ ứng dụng) đến đích xử lý (AWS Lambda, SNS, SQS…) mà không cần tự viết vòng lặp hay cronjob trên máy chủ.

**Thiết kế áp dụng cho đề tài:**
1. **Rule 1 – Kiểm tra tồn kho thấp định kỳ (`LowStockCheckRule`):**
   - Lịch chạy: `rate(15 minutes)` (hoặc `rate(1 hour)` khi vận hành thường để tiết kiệm số lượt gọi Lambda).
   - Đích (Target): hàm Lambda `CheckLowStockFunction` truy vấn RDS PostgreSQL tìm các SKU có `quantity <= reorder_threshold` và đẩy cảnh báo sang SNS.
2. **Rule 2 – Xuất báo cáo tồn kho hằng tuần (`WeeklyReportRule`):**
   - Lịch chạy: `cron(0 1 ? * MON *)` *(tương ứng 08:00 sáng thứ Hai hằng tuần theo giờ Việt Nam UTC+7)*.
   - Đích (Target): hàm Lambda `GenerateWeeklyReportFunction` tổng hợp dữ liệu nhập/xuất tuần qua, tạo file CSV/PDF, lưu vào S3 Bucket và gửi link/tóm tắt qua SNS.

**Lưu ý khi dùng trên AWS Learner Lab:**
- Quyền để EventBridge gọi Lambda cần khai báo `AWS::Lambda::Permission` (`lambda:AddPermission`) với `Principal: events.amazonaws.com` và `SourceArn` là ARN của EventBridge Rule.
- Khi cần dùng **EventBridge Scheduler** với `ExecutionRoleArn`, sử dụng trực tiếp ARN của `LabRole` có sẵn (không tạo Role mới).

---

### 2.3. Amazon SNS (Simple Notification Service)

**Khái niệm & đặc điểm cốt lõi:**
- Là dịch vụ gửi thông báo theo mô hình **Publish / Subscribe (Pub/Sub)** được quản lý hoàn toàn bởi AWS.
- Một **Topic** nhận thông điệp từ nguồn phát (*Publisher* – như Lambda hoặc CloudWatch Alarm) và phát đồng thời tới nhiều người nhận (*Subscribers* – Email, SMS, HTTP/HTTPS, SQS, Lambda).

**Thiết kế áp dụng cho đề tài (tách 2 Topic cho rõ luồng vận hành):**
1. **Topic 1 – Cảnh báo nghiệp vụ tồn kho (`inv-stock-alerts-<env>`):**
   - Nguồn phát: Lambda kiểm tra tồn kho thấp & Lambda báo cáo tuần.
   - Người nhận: Email quản lý kho / nhóm phát triển (cần bấm **Confirm subscription** trong hộp thư sau khi đăng ký).
   - Nội dung thông điệp rõ ràng: danh sách SKU dưới ngưỡng, số lượng tồn hiện tại, mức tối thiểu và thời điểm kiểm tra.
2. **Topic 2 – Cảnh báo giám sát hạ tầng (`inv-ops-alarms-<env>`):** *(phục vụ yêu cầu nâng cao số 1)*
   - Nguồn phát: **Amazon CloudWatch Alarms** theo dõi `RDS CPUUtilization`, `RDS FreeStorageSpace`, `RDS ReplicaLag` và `Lambda Errors`.
   - Người nhận: Email quản trị hệ thống để phản ứng nhanh khi hệ thống tải cao (ví dụ bài kiểm thử 10.000 SKU / 500 concurrent requests ở tuần 4).

---

### 2.4. AWS CloudFormation (Infrastructure as Code – IaC)

**Khái niệm & đặc điểm cốt lõi:**
- Cho phép mô tả toàn bộ tài nguyên AWS trong một hoặc nhiều file mẫu định dạng **YAML/JSON** (*Template*) và triển khai đồng bộ dưới dạng một **Stack**.
- Lợi ích trực tiếp cho đồ án 4 tuần:
  - **Tái lập nhanh sau mỗi phiên Learner Lab:** Môi trường Learner Lab giới hạn 4 giờ/phiên và yêu cầu xóa tài nguyên tránh tốn ngân sách; dùng CloudFormation chỉ cần 1 lệnh deploy lại toàn bộ hạ tầng giống hệt nhau.
  - **Hỗ trợ đa môi trường (`dev` / `prod`):** Dùng `Parameters` và `Mappings` trong template để tách cấu hình phát triển và cấu hình kiểm thử tải (đáp ứng yêu cầu nâng cao số 4).
  - **Dọn dẹp an toàn:** Chỉ cần xóa Stack là toàn bộ tài nguyên (VPC, Subnet, Route Table, Security Group, Alarm, Rule…) được thu hồi theo đúng thứ tự phụ thuộc *(lưu ý: S3 Bucket có bật Versioning cần làm rỗng trước khi xóa Stack)*.

**Cấu trúc chính của một CloudFormation Template:**
- `AWSTemplateFormatVersion` & `Description`: Khai báo chuẩn mẫu và mô tả.
- `Parameters`: Đầu vào linh hoạt (`Environment`, `ProjectName`, `OwnerId`, `VpcCidr`, `AlertEmail`).
- `Resources`: Khai báo từng tài nguyên AWS (`AWS::EC2::VPC`, `AWS::EC2::Subnet`, `AWS::S3::Bucket`, `AWS::SNS::Topic`, `AWS::Events::Rule`…).
- `Outputs`: Xuất ra các giá trị quan trọng (`VpcId`, `PublicSubnetIds`, `PrivateSubnetIds`, `ReportsBucketName`) để nhóm tích hợp với Backend/RDS ở Tuần 2.

---

## 3. Ràng buộc quan trọng của AWS Learner Lab (đối chiếu đề tài)

Khi triển khai thực tế từ Tuần 1 đến Tuần 4, mọi script và template CloudFormation bắt buộc tuân thủ các giới hạn sau của môn học và AWS Academy Learner Lab:

1. **Region cho phép:** Chỉ triển khai tại `us-east-1` (ưu tiên) hoặc `us-west-2`.
2. **IAM bắt buộc dùng `LabRole` / `LabInstanceProfile`:** Tuyệt đối **không tạo** `AWS::IAM::User`, `AWS::IAM::Role` hay `AWS::IAM::Policy` mới trong CLI/CloudFormation (Learner Lab sẽ từ chối quyền `AccessDenied` và vi phạm quy định đề tài).
3. **Giới hạn tài nguyên:** EC2 chỉ dùng từ `nano` đến `large`, tối đa 9 instances / 32 vCPU mỗi Region; ổ đĩa EBS tối đa 100 GB (`gp2`/`gp3`).
4. **Quy ước gắn Tag bắt buộc:** Mọi tài nguyên đều gắn ít nhất 2 tag chuẩn:
   - `Project = InventoryStockAlerts`
   - `Owner = 24110027`
   - *(Gắn bổ sung `Environment = dev`, `Week = Week1` để dễ quản lý chi phí và đối chiếu).*
5. **Dọn dẹp & kiểm soát chi phí:** Tắt hoặc xóa tài nguyên sau mỗi phiên làm việc và ghi nhận chi phí vào báo cáo cuối đợt.

---

## 4. Liên kết với công việc của Trưởng nhóm (`24110008`) sang Tuần 2

- Hạ tầng nền tảng Tuần 1 (`VPC` gồm **2 Public Subnets + 2 Private Subnets trên 2 Availability Zones** `us-east-1a` & `us-east-1b`, kèm **S3 Bucket bật Versioning**) do `24110027` khởi tạo sẽ làm đầu vào trực tiếp để Tuần 2:
  - Trưởng nhóm `24110008` đặt **RDS PostgreSQL (Multi-AZ)** vào 2 Private Subnets và đặt **Backend (Elastic Beanstalk / Lambda)** kết nối qua Security Group.
  - Thành viên `24110027` gắn tiếp **EventBridge + Lambda kiểm tra tồn kho / tạo báo cáo tuần + SNS + CloudWatch Alarms** trên đúng nền VPC/S3/CloudFormation đã dựng sẵn.
