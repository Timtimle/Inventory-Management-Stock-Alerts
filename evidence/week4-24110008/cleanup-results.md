# Dọn tài nguyên tuần 4 — Nguyễn Gia Bảo (24110008)

Account `459503953615`, region `us-east-1`, ngày 31/12/2026 (UTC+7).

## Trước khi dọn, lúc 14:23

| Tài nguyên | Trạng thái |
|---|---|
| Stack `inventory-reports-24110008-dev` (tuần 3, lượt cuối) | `CREATE_COMPLETE`, 1 bucket với 4 file báo cáo, 3 alarm, 1 dashboard, rule đã tắt |
| Stack `inventory-low-stock-24110008` (tuần 2) | `UPDATE_COMPLETE`, rule đã tắt, log chưa đặt thời hạn |
| Bucket `cf-templates-1m888rqy36yua-us-east-1` | Bucket CloudFormation tự tạo khi tải template qua Console |

Tuần 1 chỉ khảo sát dịch vụ trên tài khoản này, không triển khai stack nào.

## Các lần dọn

| Lần | Stack ID | Bắt đầu – hoàn tất | Đã xóa trong S3 | Kết quả |
|---|---|---|---:|---|
| Stack lượt cuối của tuần 3 | `f33d8160-feeb-11f1-8f20-0effe789a717` | 14:25:06 – 14:25:46 | 4 phiên bản, 0 delete marker | `DELETE_COMPLETE` |
| Stack kiểm thử tuần 4 | `77d3edb0-04eb-11f2-be32-0affcb873ebf` | 15:05:50 – 15:06:30 | 56 phiên bản, 0 delete marker | `DELETE_COMPLETE` |

Lần đầu là việc còn chờ từ tuần 3. S3 đã được làm trống, gồm cả phiên bản cũ và delete marker, trước khi xóa stack.

56 phiên bản gồm 54 file của 27 lượt tạo báo cáo và 2 phiên bản sinh ra trong bài khôi phục.

Trước khi xóa, script kiểm tra bucket có tag `Owner=24110008` và thuộc đúng stack. Rule EventBridge được tắt trước, sau đó mới xóa file và stack.

## Kiểm tra sau khi dọn

- Không còn bucket, Lambda, rule, log group, alarm hay dashboard nào mang tên `inventory-reports-24110008-dev`.
- Tài khoản không có bảng DynamoDB, API Gateway hay RDS.
- Danh sách Deleted của CloudFormation có cả ba lượt triển khai stack này (hai lượt tuần 3, một lượt tuần 4), đều `DELETE_COMPLETE`.

## Tài nguyên giữ lại

| Tài nguyên | Lý do |
|---|---|
| Stack `inventory-low-stock-24110008` | Dùng cho demo và giữ email SNS đã xác nhận. Rule `DISABLED`, log giữ 7 ngày |
| Bucket `cf-templates-…` | Bucket dùng chung do CloudFormation tạo để chứa template |
| Stack và các hàm của Learner Lab | Do AWS Academy tạo, không thuộc đồ án |

## Triển khai lại để demo

Stack tuần 4 được tạo mới hoàn toàn sau lần dọn đầu và đạt `CREATE_COMPLETE` sau 96 giây, nên template dùng lại được. Lệnh nằm trong [kịch bản demo](../../docs/demo-week4-24110008.md).

Ảnh đối chiếu: [10](10-cleanup-results.png) · [11](11-cloudformation-deleted-stacks.png) · [12](12-s3-buckets-after-cleanup.png). Dữ liệu gốc: [aws-results.jsonl](aws-results.jsonl).
