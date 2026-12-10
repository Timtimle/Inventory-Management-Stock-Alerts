# Worklog tuần 1 – Nguyễn Gia Bảo (24110008)

**Đề tài:** Inventory Management System with Stock Alerts  
**Tuần:** 04/12–11/12/2026  
**Vai trò:** Trưởng nhóm, phụ trách khảo sát backend/DB/network, thiết kế kiến trúc và báo cáo.

| Công việc | Phân công | Minh chứng | Giờ thực tế |
| --- | ---: | --- | --- |
| Tìm hiểu Lambda/Beanstalk, RDS PostgreSQL, VPC, SG | 3h | [Bản nghiên cứu](02-research-backend-rds-vpc-sg.md) và khảo sát IAM/Lambda/RDS trên AWS Console | *Chưa xác nhận* |
| Thiết kế luồng nhập/xuất, cảnh báo tồn thấp, báo cáo | 3h | [Thiết kế](architecture-design.md) | *Chưa xác nhận* |
| Xây dựng, kiểm tra sơ đồ AWS | 2h | [PNG kiến trúc](inventory-aws-native.drawio.png) | *Chưa xác nhận* |

**Tổng dự kiến:** 8h. **Tổng thực tế:** Chưa xác nhận. Thời gian thực hiện thực tế đang được tổng hợp từ nhật ký công việc.

## Hoạt động đã có bằng chứng

- Khảo sát AWS Academy Learner Lab của cá nhân ở vùng `us-east-1`: IAM LabRole, Lambda Console, RDS Dashboard.
- [Ảnh IAM LabRole](../evidence/week1-24110008/02-iam-labrole.png) ghi nhận cấu hình quyền được cấp trên môi trường thực hành AWS Academy Learner Lab.
- Thiết kế sơ đồ AWS và báo cáo nhóm trong `docs/`. Khoa triển khai VPC/S3 trên tài khoản riêng, có stack CloudFormation `CREATE_COMPLETE` và ảnh xác minh.
- API backend và RDS PostgreSQL chưa được triển khai trong tuần báo cáo.

## Công cụ hỗ trợ và kiểm tra

ChatGPT hỗ trợ tổng hợp tài liệu về dịch vụ AWS, biên tập nội dung báo cáo và xây dựng bản nháp sơ đồ kiến trúc. Phần triển khai VPC và S3 được ghi nhận bằng template CloudFormation và ảnh chụp thực tế từ AWS Console.

## Việc tiếp theo

- Xác nhận số giờ thực tế.
- Thống nhất một AWS Learner Lab account để tích hợp backend với mạng/DB/S3 tuần 2.
- Kiểm tra liên kết GitHub, báo cáo Word, nhật ký làm việc trước khi nộp.
