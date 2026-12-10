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
- Tuần 2 – Triển khai backend và cơ sở dữ liệu
- Tuần 3 – Cảnh báo, báo cáo và giám sát
- Tuần 4 – Kiểm thử, khôi phục và hoàn thiện

## Tài liệu

- [Báo cáo tuần 1](docs/BaoCaoTuan1.docx)
- [Phân công công việc](docs/phancongtuan1.md)
- [Thiết kế kiến trúc](docs/architecture-design.md)
- [Sơ đồ hệ thống](docs/inventory-aws-native.drawio.png)
- [Hạ tầng CloudFormation](infra/foundation-vpc-s3.yaml)
- [Minh chứng AWS](evidence/)