# Kết quả kiểm thử AWS tuần 4

**Nguồn** — Terminal AWS Academy Learner Lab, tài khoản `595433644752`, region `us-east-1`. Kết quả ghi lúc **16:15:45 UTC ngày 30/12/2026** (**23:15:45 UTC+07**).

| Bước | Kết quả quan sát |
| --- | --- |
| `GET /health` không ký | HTTP 403 |
| `GET /health` ký SigV4 | HTTP 200, PostgreSQL TLSv1.3, `ca_verified=true` |
| Nhập kho | SKU `SKU-W4-35e991fd6d` từ 10 lên 15 |
| Xuất kho | Từ 15 xuống 3 |
| Xuất vượt tồn | HTTP 400, tồn vẫn 3, lịch sử có 3 bản ghi |
| Báo cáo tích hợp | 3 dòng, CSV có đúng SKU mới, tồn 3, ngưỡng 5 và trạng thái `LOW_STOCK`. Tệp PDF có header và dấu kết thúc hợp lệ. |

Lambda báo cáo xuất hai object vào bucket `inv-alerts-week3-reports-24110027-reports-h8sigwsuv31v`. Tiền tố object chung là `reports/20261230T161541Z-63d09c0a-dd1a-431c-88a8-cc570d4dbe3e`, với đuôi `.csv` và `.pdf`.

## Hiệu năng

`GET /inventory` ký SigV4, 20 yêu cầu, tối đa 4 đồng thời. **20 HTTP 200**, không có HTTP 429 hay lỗi khác.

| Min | Trung bình | p50 | p95 | Max |
| ---: | ---: | ---: | ---: | ---: |
| 333,09 ms | 432,34 ms | 360,03 ms | 921,32 ms | 930,28 ms |

Các giá trị được chép từ kết quả terminal AWS. Đây là phép đo trên lô yêu cầu nhỏ, gồm thời gian nhận thân phản hồi.
