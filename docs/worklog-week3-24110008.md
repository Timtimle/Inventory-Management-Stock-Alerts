# Worklog tuần 3 — Nguyễn Gia Bảo (24110008)

Ngày 23/12/2026, UTC+7. Phân công 3 giờ báo cáo, 3 giờ giám sát và 2 giờ IaC/kiểm thử.

| Bắt đầu – kết thúc | Khoảng ghi nhận | Nghiên cứu, thực hiện và kết quả | Ảnh | Commit |
|---|---|---|---|---|
| 21:13:16–21:17:04 | 3 phút 48 giây | Đối chiếu nhánh tuần 2, template, schema, ảnh mẫu và ghi nhận AWS account/Region. Viết nguồn báo cáo, IaC và chạy 6/6 unit tests trên máy trạm bằng Python 3.11 | — | 76a680c1ef4c0ea6d7937bed5feafeab1c99fa80 · dc636f1c482ab25db102094feb81ab02df2e5e48 |
| 21:18:20–21:19:11 | 51 giây | Khoảng từ lúc CloudFormation staging lưu template đã qua Validate đến sự kiện tạo stack dev. Kiểm tra lại SNS tuần 2 có subscription Confirmed | — | dc636f1c482ab25db102094feb81ab02df2e5e48 |

Tổng hai khoảng phiên đầu có mốc đối chiếu là **4 phút 39 giây có AI hỗ trợ**. AI hỗ trợ nghiên cứu cấu hình, đọc repo, viết mã, unit tests, thao tác Console và tài liệu. Phiên đầu dừng ở giai đoạn xác minh tài nguyên theo yêu cầu của người dùng. Phiên tiếp theo tiếp tục kiểm thử trên cùng stack.

Các khoảng nghiên cứu độc lập và thời gian làm việc ngoài các mốc ghi nhận được tổng hợp theo ước tính của sinh viên ở cuối worklog.

## Phiên kiểm thử AWS tiếp theo

| Bắt đầu – kết thúc | Khoảng ghi nhận | Công việc và kết quả | Ảnh | Commit đối chiếu |
|---|---|---|---|---|
| 21:27:47–21:33:10 | 5 phút 23 giây | AI hỗ trợ chạy Lambda, kiểm tra PDF/CSV tải từ S3, theo dõi hai lượt EventBridge, gây lỗi có kiểm soát, xác nhận SNS/email và Lambda phục hồi. Các mốc đầu/cuối dựa trên lượt Lambda và Alarm History | Chưa có ảnh desktop đạt yêu cầu | dc636f1c482ab25db102094feb81ab02df2e5e48 · [Kết quả phiên này](../evidence/week3-24110008/results.md) |

**Tổng thời gian có mốc đối chiếu qua hai phiên là 10 phút 02 giây.** Số này chỉ cộng các cửa sổ quan sát đã ghi, không quy đổi thành thời lượng nghiên cứu của sinh viên.

## Thu thập minh chứng trên một màn hình

| Bắt đầu – kết thúc | Khoảng ghi nhận | Công việc | Ảnh và commit đối chiếu |
|---|---|---|---|
| 22:17 (mốc ảnh) | — | AI hỗ trợ chụp stack và 10 tài nguyên đã tạo thành công | [Ảnh stack của lượt đầu](https://github.com/Timtimle/Inventory-Management-Stock-Alerts/blob/17e58b14b5f95d2a73be1fc3bcd0d5065c63f845/evidence/week3-24110008/02-cloudformation-stack.png) |
| 22:23–22:28 | 5 phút theo taskbar | AI hỗ trợ chụp và rà soát các ảnh AWS và email, lưu cặp báo cáo thật. Đối chiếu với lần kiểm thử đã ghi | [Checklist](../evidence/week3-24110008/CHECKLIST_MINH_CHUNG.md) · 8f72ad4081c08a341777e10023f26a28280768f4 |

Các mốc chụp có độ chính xác đến phút. Khoảng này ghi riêng với thời lượng kiểm thử AWS và giờ nghiên cứu do sinh viên xác nhận.

## Lượt kiểm thử và chụp lại ngày 23/12/2026

| Mốc (UTC+7) | Công việc và kết quả |
|---|---|
| 23:14:37–23:18:49 | Tạo lại stack dev bằng template CloudFormation có sẵn. Xác minh 10 tài nguyên, Lambda thủ công và theo lịch, 4 tệp S3, lỗi có kiểm soát và SNS. Rule EventBridge được tắt sau kiểm thử |
| 23:20:40–23:21:55 | Nguyễn Gia Bảo tự chụp các ảnh được chọn bằng Windows Snipping Tool. Xem [checklist](../evidence/week3-24110008/CHECKLIST_MINH_CHUNG.md) và [kết quả](../evidence/week3-24110008/results.md) |

## Tổng hợp thời gian có mốc đối chiếu

| Khoảng giờ (UTC+7) | Thời lượng | Căn cứ |
|---|---:|---|
| 21:13:16–21:17:04 | 3 phút 48 giây | Mốc phiên chuẩn bị và kiểm thử cục bộ |
| 21:18:20–21:19:11 | 51 giây | Mốc staging và CloudFormation lượt đầu |
| 21:27:47–21:33:10 | 5 phút 23 giây | Lambda và Alarm History lượt đầu |
| 22:23–22:28 | Khoảng 5 phút | Taskbar trong bộ ảnh lượt đầu |
| 22:33:19–22:33:56 | 37 giây | Các sự kiện xóa tài nguyên và stack lượt đầu |
| 23:14:37–23:18:49 | 4 phút 12 giây | Mốc tạo stack và gửi cảnh báo lượt cuối |
| 23:20:40–23:21:55 | 1 phút 15 giây | Tên tệp gốc của ảnh đầu và ảnh cuối được chọn, do Bảo chụp |

Cộng các khoảng có mốc đến giây được **16 phút 06 giây**, cộng thêm khoảng **5 phút** chụp ảnh lượt đầu. Đây là các khoảng quan sát có mốc đầu và cuối, gồm thao tác của Bảo, thao tác có AI hỗ trợ và thời gian AWS xử lý. Các ảnh đứng riêng ở 22:17 và 23:01 chỉ xác nhận thời điểm.

**Tổng thời gian làm việc tuần 3 do Nguyễn Gia Bảo tự xác nhận (ước tính): khoảng 8 giờ**, bao gồm thời gian nghiên cứu, chuẩn bị, triển khai và kiểm thử có AI hỗ trợ, đối chiếu kết quả, thu thập minh chứng và hoàn thiện tài liệu. Tổng này đã bao gồm các khoảng có mốc đối chiếu nêu trên, không cộng thêm lần nữa. Phân bổ 3 giờ + 3 giờ + 2 giờ là kế hoạch; chưa có nhật ký bắt đầu/kết thúc riêng cho toàn bộ thời gian còn lại, nên không thể xác minh độc lập đủ 8 giờ.

Phiên hoàn thiện tài liệu không truy cập được phiên AWS. Trạng thái xác minh gần nhất của rule EventBridge là `Disabled` (ảnh chụp lúc 23:21:09). Việc làm trống bucket demo của lượt cuối, bao gồm các phiên bản và delete marker, và trạng thái `DELETE_COMPLETE` của stack lượt cuối vẫn chờ xác minh.
