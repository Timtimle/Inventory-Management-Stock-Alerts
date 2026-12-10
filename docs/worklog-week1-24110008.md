# Worklog tuần 1 – Nguyễn Gia Bảo (24110008)

**Đề tài:** Inventory Management System with Stock Alerts  
**Tuần:** 04/12–11/12/2026  
**Vai trò:** Trưởng nhóm, phụ trách khảo sát backend/DB/network, thiết kế kiến trúc và báo cáo.

| Công việc | Phân công | Minh chứng | Giờ thực tế |
| --- | ---: | --- | --- |
| Tìm hiểu Lambda/Beanstalk, RDS PostgreSQL, VPC, SG | 3h | [Bản nghiên cứu](02-research-backend-rds-vpc-sg.md) và khảo sát IAM/Lambda/RDS trên AWS Console | *Chưa xác nhận* |
| Thiết kế luồng nhập/xuất, cảnh báo tồn thấp, báo cáo | 3h | [Thiết kế](architecture-design.md) | *Chưa xác nhận* |
| Xây dựng, kiểm tra sơ đồ AWS | 2h | [PNG kiến trúc](inventory-aws-native.drawio.png) | *Chưa xác nhận* |

**Tổng dự kiến:** 8h. **Tổng thực tế:** Chưa xác nhận. Trước khi nộp, sinh viên tự điền thời gian đã làm thực sự; không coi thời gian dự kiến là giờ đã hoàn thành.

## Hoạt động đã có bằng chứng

- Khảo sát AWS Academy Learner Lab của cá nhân ở vùng `us-east-1`: IAM LabRole, Lambda Console, RDS Dashboard.
- [Ảnh IAM LabRole](../evidence/week1-24110008/02-iam-labrole.png) là ảnh khảo sát môi trường, **không phải** bằng chứng tạo Lambda/RDS.
- Thiết kế sơ đồ AWS và báo cáo nhóm trong `docs/`. Khoa triển khai VPC/S3 trên tài khoản riêng, có stack CloudFormation `CREATE_COMPLETE` và ảnh xác minh.
- Chưa tạo backend API hoặc RDS PostgreSQL chạy thực tế trên tài khoản Bảo.

## Công cụ hỗ trợ và kiểm tra

ChatGPT được sử dụng để hỗ trợ tổng hợp nội dung AWS, cấu trúc tài liệu, biên tập báo cáo và dựng bản nháp sơ đồ. Người thực hiện cần rà soát cấu hình, các giả định kỹ thuật và có khả năng giải thích sơ đồ trước khi xác nhận hoặc bảo vệ. Ảnh chụp AWS Console là từ môi trường thật.

## Việc tiếp theo

- Xác nhận số giờ thực tế.
- Thống nhất một AWS Learner Lab account để tích hợp backend với mạng/DB/S3 tuần 2.
- Kiểm tra liên kết GitHub, báo cáo Word, nhật ký làm việc trước khi nộp.
