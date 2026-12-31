# Chi phí và tối ưu tuần 4 — Nguyễn Gia Bảo (24110008)

Account `459503953615`, region `us-east-1`. Số liệu Cost Explorer đọc lúc 14:23 ngày 31/12/2026, đã loại credit và hoàn tiền.

## Chi phí thực tế tháng 12

| Khoản | Lượng dùng | Chi phí (USD) |
|---|---:|---:|
| CloudWatch Dashboard | 0,2325 dashboard-tháng | 0,697581 |
| CloudWatch Alarm | 0,7015 alarm-tháng | 0,070150 |
| S3 request, CloudWatch GetMetricData | | 0,001244 |
| Lambda, SNS, CloudFormation | | 0,000000 |
| **Tổng** | | **0,768975** |

Dashboard chiếm khoảng 91% chi phí. Lượng 0,2325 tương ứng khoảng 173 giờ, khớp với thời gian stack tuần 3 còn sót lại từ tối 23/12. Alarm cũng tính phí theo đúng khoảng đó. Nói cách khác, gần như toàn bộ tiền phát sinh vì chưa dọn stack sau demo.

Chi phí của buổi kiểm thử ngày 31/12 chưa có trong số liệu trên do Cost Explorer cập nhật trễ.

## Cấu hình trước và sau

| Hạng mục | Trước | Sau | Lý do |
|---|---|---|---|
| Lambda memory | 128 MB | 512 MB | Lượt nguội giảm từ 13,0 xuống 3,2 giây, tiền mỗi lượt gần như không đổi |
| Lambda timeout | 30 giây | 15 giây | Gấp hơn 4 lần thời gian chạy thật, chặn sớm nếu hàm bị treo |
| EventBridge | `rate(1 minute)`, tắt | Mỗi ngày lúc 07:00 (00:00 UTC), tắt | Báo cáo chỉ cần tạo mỗi ngày một lần |
| Dashboard | Luôn tạo | Mặc định không tạo, bật bằng `EnableDashboard=true` khi demo | Khoản tốn nhất |
| Log cảnh báo tồn thấp | Không hết hạn | Giữ 7 ngày | Tránh log tích lũy |
| Log báo cáo | 7 ngày | 7 ngày | Giữ nguyên |
| S3 | Giữ mọi phiên bản | Báo cáo hết hạn sau 30 ngày, phiên bản cũ sau thêm 7 ngày | Versioning không làm dung lượng tăng mãi |

## Lambda, tính cho lượt nguội

Lịch chạy mỗi ngày một lần nên lượt nào cũng là khởi động nguội. Thời gian tính tiền gồm cả Init.

| Bộ nhớ | Thời gian tính tiền | USD mỗi lượt |
|---:|---:|---:|
| 128 MB | 13.082 ms | 0,00002745 |
| 256 MB | 6.208 ms | 0,00002607 |
| 512 MB | 3.259 ms | 0,00002736 |
| 1.024 MB | 1.667 ms | 0,00002798 |

Mức 256 MB rẻ nhất, nhưng chỉ hơn 512 MB khoảng 0,00004 USD mỗi tháng. Chọn 512 MB để còn cách xa ngưỡng alarm 10 giây. Tối ưu này giúp chạy nhanh và hết báo động, còn phần tiết kiệm thật nằm ở CloudWatch.

## Ước tính theo tháng

Giả định: stack bật cả tháng, mỗi ngày tạo một báo cáo 10.000 SKU (1,49 MB cho hai file), 30 lượt, không tính free tier.

| Khoản | Trước (USD) | Sau (USD) |
|---|---:|---:|
| 1 dashboard | 3,0000 | 0,0000 |
| 3 alarm | 0,3000 | 0,3000 |
| Lambda, 30 lượt | 0,0008 | 0,0008 |
| S3 lưu trữ | mỗi tháng cộng thêm khoảng 0,0010 | tối đa khoảng 0,0013 |
| S3 PUT, 60 lần | 0,0003 | 0,0003 |
| **Tổng** | **khoảng 3,30** | **khoảng 0,30** |

Giảm khoảng 91%. Nếu xóa stack sau mỗi buổi demo thì chỉ trả theo giờ. Một buổi 8 tiếng có bật dashboard tốn khoảng 0,04 USD.

Stack cảnh báo `inventory-low-stock-24110008` được giữ lại. Khi rule tắt, stack này không có alarm hay dashboard nên không phát sinh khoản nào đáng kể.

## Nguồn giá

Truy cập ngày 31/12/2026.

- Lambda x86: 0,0000166667 USD/GB-giây và 0,20 USD/triệu request. [AWS Lambda Pricing](https://aws.amazon.com/lambda/pricing/)
- Alarm chuẩn: 0,10 USD/tháng. [Amazon CloudWatch Pricing](https://aws.amazon.com/cloudwatch/pricing/)
- Dashboard 3,00 USD/tháng, S3 Standard 0,023 USD/GB-tháng, PUT 0,005 USD/1.000 request. [Bảng giá trong tài liệu AWS Solutions](https://docs.aws.amazon.com/solutions/latest/automated-security-response-on-aws/cost.html)

Đơn giá dashboard và alarm khớp với Cost Explorer: 0,697581 / 0,2325 ≈ 3,00 và 0,070150 / 0,7015 = 0,10.
