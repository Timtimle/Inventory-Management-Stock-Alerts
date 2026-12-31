# Worklog tuần 4 — Mai Anh Khoa (24110027)

**Đề tài** — Inventory Management System with Stock Alerts · **Nhánh** `week4`

**Môi trường đã kiểm thử** — AWS Academy Learner Lab, account `595433644752`, `us-east-1`, 30/12/2026.

| Công việc | Giờ phân bổ | Khung giờ quan sát được ngày 30/12/2026 (UTC+07) | Kết quả |
| --- | ---: | --- | --- |
| Tích hợp backend, API Gateway, RDS, nhập xuất và báo cáo | 3 giờ | **23:15:41–23:15:45**. Từ mốc xuất PDF/CSV đến mốc tổng kết của lượt test. Giờ bắt đầu các bước API chưa được log ghi lại. | HTTP 403 khi không ký và HTTP 200 với SigV4, TLSv1.3. Nhập và xuất đúng số lượng, rollback khi xuất vượt tồn, CSV và PDF được tạo từ RDS. |
| Hiệu năng, khôi phục và chi phí RDS | 3 giờ | **23:10:06–23:16:38**. RDS ghi mốc tạo lúc 23:10:06 và log xác minh dữ liệu lúc 23:16:38. Số đo hiệu năng được ghi lúc 23:15:45, trong khi chờ bản restore. | 20/20 HTTP 200, p50 360,03 ms, p95 921,32 ms. Restore sang RDS private, đọc hai SKU với tồn 4 qua TLS và đối chiếu bằng CSV tuần 3. |
| Dọn, minh chứng và demo | 2 giờ | **23:17:57–23:18:58**. Từ lần ghi cuối của log lệnh dọn đến lần truy vấn trạng thái tiếp theo. RDS dừng, xóa bản restore và End Lab được xác nhận sau đó. Giờ soạn demo chưa được ghi riêng. | Đã xóa Lambda kiểm thử và bản RDS restore, xác nhận RDS chính đã dừng. Snapshot nguồn còn, lịch báo cáo đã tắt. Đã End Lab. Có kịch bản demo backend và bảng kết quả lấy từ terminal thật. |

Tổng **8 giờ phân bổ theo kế hoạch**. Các khung giờ trong bảng là mốc quan sát từ AWS và log terminal, có phần chạy song song. Chưa có nhật ký đủ để quy đổi thành tổng số giờ làm thực tế. AI hỗ trợ rà soát kịch bản, thao tác Learner Lab được ủy quyền, tổng hợp kết quả và viết tài liệu.

Các bước AWS được chạy theo giai đoạn qua terminal để quan sát và xác minh trước khi dọn. Các script trong repo dùng để chạy lại. Bộ test local đạt 26/26.

- [Minh chứng tích hợp và hiệu năng](../evidence/week4-24110027/e2e-performance.md)
- [Checklist và ảnh AWS](../evidence/week4-24110027/CHECKLIST_MINH_CHUNG.md)
- [Minh chứng khôi phục và dọn](../evidence/week4-24110027/restore-cleanup.md)
- [Phân tích hiệu năng và chi phí](week4-cost-optimization-24110027.md)
- [Kịch bản demo backend](demo-backend-week4-24110027.md)
