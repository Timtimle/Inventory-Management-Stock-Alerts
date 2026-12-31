# Inventory Management System with Stock Alerts

Đồ án môn Điện toán đám mây, học kỳ 1, đợt 2 (2026–2027).

**Giảng viên:** Huỳnh Xuân Phụng

**Thành viên:**
- Nguyễn Gia Bảo – 24110008
- Mai Anh Khoa – 24110027

## Tổng quan

Hệ thống quản lý nhập xuất kho, theo dõi tồn kho và cảnh báo khi số lượng sản phẩm xuống dưới ngưỡng. Hệ thống được thiết kế trên AWS, sử dụng PostgreSQL, các dịch vụ xử lý theo lịch và S3 để lưu báo cáo định kỳ.

## Tiến độ thực hiện

- [Tuần 1 – Nghiên cứu, thiết kế và chuẩn bị hạ tầng](https://github.com/Timtimle/Inventory-Management-Stock-Alerts/tree/week1)
- [Tuần 2 – Triển khai backend và cơ sở dữ liệu](https://github.com/Timtimle/Inventory-Management-Stock-Alerts/tree/week2)
- [Tuần 3 – Cảnh báo, báo cáo và giám sát](https://github.com/Timtimle/Inventory-Management-Stock-Alerts/tree/week3)
- [Tuần 4 – Kiểm thử tổng thể, tối ưu chi phí, dọn tài nguyên và demo](https://github.com/Timtimle/Inventory-Management-Stock-Alerts/tree/week4)

## Tài liệu

- [Báo cáo tuần 1](docs/BaoCaoTuan1.docx)
- [Báo cáo tuần 2](docs/BaoCaoTuan2.docx)
- [Báo cáo tuần 3](docs/BaoCaoTuan3.docx)
- [Báo cáo tuần 4](docs/BaoCaoTuan4.docx)
- [Phân công công việc](docs/phancongtuan1.md)
- [Worklog tuần 2 (24110027)](docs/worklog-week2-24110027.md)
- [Thiết kế kiến trúc](docs/architecture-design.md)
- [Sơ đồ hệ thống](docs/inventory-aws-native.drawio.png)
- [Schema PostgreSQL (Tuần 2)](db/schema.sql)
- [Lambda API (Tuần 2)](src/lambda_api/handler.py)
- [Hạ tầng CloudFormation Tuần 1](infra/foundation-vpc-s3.yaml)
- [Hạ tầng CloudFormation Tuần 2](infra/week2-rds-lambda-apigw.yaml)
- [Minh chứng AWS](evidence/)
