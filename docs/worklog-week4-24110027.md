# Worklog tuần 4 — Mai Anh Khoa (24110027)

**Đề tài** — Inventory Management System with Stock Alerts · **Nhánh** `week4`

**Môi trường đã kiểm thử** — AWS Academy Learner Lab, account `595433644752`, `us-east-1`, 30/12/2026.

| Công việc | Giờ phân bổ | Kết quả |
| --- | ---: | --- |
| Tích hợp backend, API Gateway, RDS, nhập xuất và báo cáo | 3 giờ | HTTP 403 khi không ký và HTTP 200 với SigV4, TLSv1.3. Nhập và xuất đúng số lượng, rollback khi xuất vượt tồn, CSV và PDF được tạo từ RDS. |
| Hiệu năng, khôi phục và chi phí RDS | 3 giờ | 20/20 HTTP 200, p50 360,03 ms, p95 921,32 ms. Restore sang RDS private, đọc hai SKU với tồn 4 qua TLS và đối chiếu bằng CSV tuần 3. |
| Dọn, minh chứng và demo | 2 giờ | Đã xóa Lambda kiểm thử và bản RDS restore, xác nhận RDS chính đã dừng. Snapshot nguồn còn, lịch báo cáo đã tắt. Đã End Lab. Có kịch bản demo backend và bảng kết quả lấy từ terminal thật. |

Tổng **8 giờ phân bổ theo kế hoạch**. Bảng không dùng con số phân bổ để xác nhận giờ làm thực tế. AI hỗ trợ rà soát kịch bản, thao tác Learner Lab được ủy quyền, tổng hợp kết quả và viết tài liệu.

Các bước AWS được chạy theo giai đoạn qua terminal để quan sát và xác minh trước khi dọn. Các script trong repo dùng để chạy lại. Bộ test local đạt 26/26.

- [Minh chứng tích hợp và hiệu năng](../evidence/week4-24110027/e2e-performance.md)
- [Minh chứng khôi phục và dọn](../evidence/week4-24110027/restore-cleanup.md)
- [Phân tích hiệu năng và chi phí](week4-cost-optimization-24110027.md)
- [Kịch bản demo backend](demo-backend-week4-24110027.md)
