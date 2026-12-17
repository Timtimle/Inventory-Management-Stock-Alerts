# Week 2 – Nguyễn Gia Bảo (24110008)

**Inventory Management System with Stock Alerts** · 17/12/2026 · nhánh `week2` · UTC+7

Đã xác minh luồng EventBridge → Lambda → SNS → email bằng dữ liệu mẫu **SKU001, tồn 3, ngưỡng 5**. Backend và PostgreSQL do Mai Anh Khoa triển khai riêng. Phiên này không kiểm thử tích hợp RDS.

## Bảng tổng hợp báo cáo

| Công việc | Tài nguyên | Kết quả | Ảnh | Commit và tệp cố định |
|---|---|---|---|---|
| Kiểm thử cục bộ | AWS SDK giả lập | 3/3 đạt, gồm gọi thủ công, chạy lịch và lỗi publish | Không có ảnh terminal | [b6f09e6 · tests](https://github.com/Timtimle/Inventory-Management-Stock-Alerts/blob/b6f09e6a09090d29373a4773d460af31a3cdc256/tests/test_demo_24110008.py) |
| Triển khai demo | CloudFormation, LabRole, Lambda Python 3.12, SNS | UPDATE_COMPLETE, 5 tài nguyên | [11](https://github.com/Timtimle/Inventory-Management-Stock-Alerts/blob/d329ffa891f3f18641561f3ae00379d0a6d68f06/evidence/week2-24110008/11-stack-resources.png) [03](https://github.com/Timtimle/Inventory-Management-Stock-Alerts/blob/d329ffa891f3f18641561f3ae00379d0a6d68f06/evidence/week2-24110008/03-lambda-function.png) [01](https://github.com/Timtimle/Inventory-Management-Stock-Alerts/blob/d329ffa891f3f18641561f3ae00379d0a6d68f06/evidence/week2-24110008/01-sns-topic.png) | [1d6b558 · template và Lambda](https://github.com/Timtimle/Inventory-Management-Stock-Alerts/blob/1d6b558ae77378e23e554bf9c8e4f9d1c69d97a6/infra/week2-demo-24110008.yaml) |
| Test thủ công | Lambda → SNS | Publish đạt, lúc đó chưa có subscription | [05](https://github.com/Timtimle/Inventory-Management-Stock-Alerts/blob/d329ffa891f3f18641561f3ae00379d0a6d68f06/evidence/week2-24110008/05-lambda-test.png) | [1d6b558 · Test gốc](https://github.com/Timtimle/Inventory-Management-Stock-Alerts/blob/1d6b558ae77378e23e554bf9c8e4f9d1c69d97a6/evidence/week2-24110008/05-lambda-test.png) |
| Cập nhật stack | Mail, Invoke | Confirmed, quyền giới hạn theo ARN rule | [02](https://github.com/Timtimle/Inventory-Management-Stock-Alerts/blob/d329ffa891f3f18641561f3ae00379d0a6d68f06/evidence/week2-24110008/02-sns-subscription-confirmed.png) [08](https://github.com/Timtimle/Inventory-Management-Stock-Alerts/blob/d329ffa891f3f18641561f3ae00379d0a6d68f06/evidence/week2-24110008/08-lambda-permission.png) | [d329ffa · quyền](https://github.com/Timtimle/Inventory-Management-Stock-Alerts/blob/d329ffa891f3f18641561f3ae00379d0a6d68f06/evidence/week2-24110008/08-lambda-permission.png) |
| Kiểm thử theo lịch | EventBridge, CloudWatch, SNS | Một lần gọi theo lịch, email nhận lúc 18:10, rule tự tắt | [10](https://github.com/Timtimle/Inventory-Management-Stock-Alerts/blob/d329ffa891f3f18641561f3ae00379d0a6d68f06/evidence/week2-24110008/10-rule-enabled.png) [07](https://github.com/Timtimle/Inventory-Management-Stock-Alerts/blob/d329ffa891f3f18641561f3ae00379d0a6d68f06/evidence/week2-24110008/07-cloudwatch-logs.png) [06](https://github.com/Timtimle/Inventory-Management-Stock-Alerts/blob/d329ffa891f3f18641561f3ae00379d0a6d68f06/evidence/week2-24110008/06-sns-email.png) [04](https://github.com/Timtimle/Inventory-Management-Stock-Alerts/blob/d329ffa891f3f18641561f3ae00379d0a6d68f06/evidence/week2-24110008/04-eventbridge-rule.png) | [d329ffa · kết quả và mã đối chiếu](https://github.com/Timtimle/Inventory-Management-Stock-Alerts/blob/d329ffa891f3f18641561f3ae00379d0a6d68f06/evidence/week2-24110008/results.md) |
| Kiểm tra trước cập nhật | Topic, Lambda, rule | Chỉ có 3 tag hệ thống CloudFormation, thiếu Project và Owner | [01](https://github.com/Timtimle/Inventory-Management-Stock-Alerts/blob/d329ffa891f3f18641561f3ae00379d0a6d68f06/evidence/week2-24110008/01-sns-topic.png) [03](https://github.com/Timtimle/Inventory-Management-Stock-Alerts/blob/d329ffa891f3f18641561f3ae00379d0a6d68f06/evidence/week2-24110008/03-lambda-function.png) [09](https://github.com/Timtimle/Inventory-Management-Stock-Alerts/blob/d329ffa891f3f18641561f3ae00379d0a6d68f06/evidence/week2-24110008/09-rule-tags.png) | [d329ffa · tag rule](https://github.com/Timtimle/Inventory-Management-Stock-Alerts/blob/d329ffa891f3f18641561f3ae00379d0a6d68f06/evidence/week2-24110008/09-rule-tags.png) |

Tài khoản `459503953615`, Region `us-east-1`. Stack, topic, hàm và rule cùng tên `inventory-low-stock-24110008`. Rule `rate(1 minute)` hiện **Disabled**. Email có cùng RequestId `1a51c2f6-1967-45fc-a9e8-db216f7e2fa1` với log nguồn `aws.events`. [Checklist ảnh](../evidence/week2-24110008/CHECKLIST_MINH_CHUNG.md).

| Bổ sung tag | SNS, Lambda, EventBridge | Đã xác minh `Project=InventoryStockAlerts`, `Owner=24110008`. Rule Disabled | [12](https://github.com/Timtimle/Inventory-Management-Stock-Alerts/blob/d9a80040078db310e1cc2c19006967b4cf76a3b2/evidence/week2-24110008/12-sns-tags.png) [13](https://github.com/Timtimle/Inventory-Management-Stock-Alerts/blob/d9a80040078db310e1cc2c19006967b4cf76a3b2/evidence/week2-24110008/13-lambda-tags.png) [14](https://github.com/Timtimle/Inventory-Management-Stock-Alerts/blob/d9a80040078db310e1cc2c19006967b4cf76a3b2/evidence/week2-24110008/14-eventbridge-tags.png) [15](https://github.com/Timtimle/Inventory-Management-Stock-Alerts/blob/d9a80040078db310e1cc2c19006967b4cf76a3b2/evidence/week2-24110008/15-stack-tags-update.png) | [d9a8004 · template](https://github.com/Timtimle/Inventory-Management-Stock-Alerts/blob/d9a80040078db310e1cc2c19006967b4cf76a3b2/infra/week2-demo-24110008.yaml) |

## Nhật ký thực hiện

| Bắt đầu – kết thúc | Thời lượng | Công việc |
|---|---:|---|
| 15:15:50–15:20:00 | 4 phút 10 giây | Kiểm tra lab, LabRole, repo và chuẩn bị template |
| 15:20:00–15:25:00 | 5 phút | Unit test và tạo stack lúc 15:24:50, Email trống |
| 15:25:00–15:29:00 | 4 phút | Xác minh topic, Lambda và Test lúc 15:28:54 |
| 15:29:00–15:33:08 | 4 phút 08 giây | Đối chiếu log, target, lịch tắt và bộ ảnh đầu |
| 15:36:38–15:36:41 | 3 giây | Khoảng sự kiện CloudFormation xác minh được khi thêm Mail và Invoke. Không tính thời gian chuẩn bị chưa có mốc |
| 18:03:38–18:06:44 | 3 phút 06 giây | Kiểm tra Git, phiên lab, chi phí, subscription và chụp thử |
| 18:06:44–18:09:04 | 2 phút 20 giây | Kiểm tra LabRole, SourceArn, cơ chế DisableRule và tag |
| 18:09:04–18:10:24 | 1 phút 20 giây | Bật lịch, quan sát rule tự tắt và kiểm tra target |
| 18:10:24–18:13:49 | 3 phút 25 giây | Đối chiếu log thủ công, log theo lịch và Gmail |
| 18:13:49–18:15:33 | 1 phút 44 giây | Chụp lại topic, đối chiếu stack và 5 tài nguyên |
| 18:15:33–18:16:19 | 46 giây | Rà soát ảnh, lưu kết quả, commit minh chứng |
| 18:26:39–18:29:13 | 2 phút 34 giây | Đối chiếu quy ước tuần 1, sửa template, kiểm tra Email và bản xem trước |
| 18:29:13–18:31:56 | 2 phút 43 giây | Cập nhật tại chỗ, xác minh ID, tag và lịch tắt, lưu ảnh 12–15 |

**Tổng thời gian đã xác minh là 35 phút 19 giây** tính đến commit d9a8004. Phiên bổ sung tag kéo dài 5 phút 17 giây. Các phiên trước có 30 phút 02 giây gồm phiên đầu 17 phút 18 giây, 3 giây sự kiện cập nhật và phiên tiếp tục 12 phút 41 giây. Không tính thời gian gián đoạn hay thời gian viết báo cáo sau mốc trên. Đây là các khoảng có AI hỗ trợ viết mã, thao tác Console, kiểm thử, thu thập ảnh và tài liệu. Sinh viên tự bổ sung thời gian nghiên cứu, thiết kế, học tập và trao đổi nhóm.

## Giới hạn quan sát

- LabRole có VocLabPolicy1–3. Phiên lab bị từ chối `access-analyzer:ListPolicyGenerations` và `iam:GetPolicy`. Đã đọc được policy tài nguyên của Lambda và xác minh invoke thực tế.
- Console Home hiển thị chi phí tháng hiện tại 0,00 USD khi kiểm tra. Đây là số liệu tài khoản tại thời điểm xem, chưa tách riêng theo stack. Không tạo RDS, NAT Gateway hay VPC endpoint.
- Đã bổ sung hai tag theo quy ước tuần 1. Stack giữ nguyên 5 tài nguyên, ID quyền Invoke và subscription Mail. Email vẫn Confirmed. Không bật lịch hoặc gửi thêm email trong lần cập nhật này. Không có ảnh riêng cho bảng chi phí và từng bước nhập biểu mẫu. Ảnh 08 thể hiện LabRole trong cấu hình Lambda.
