# Quy trình: Quy trình Xử lý Sự cố Ngoài Giờ Hành chính

## Thông tin chung

| Trường | Nội dung |
|---|---|
| Mã quy trình | QT-CNTT-001 |
| Phòng ban chủ trì | Phòng CNTT / Trực ban Chi nhánh |
| Phiên bản | 2.3 (Cập nhật 08/2024) |
| SLA | Sự cố Core Banking: khắc phục trong 4 giờ; Sự cố ATM: khắc phục trong 2 giờ |

## Các bước thực hiện

| Bước | Hoạt động | Người thực hiện | Mô tả | Thời gian |
|---|---|---|---|---|
| 1 | Phát hiện sự cố | Hệ thống Monitoring / Trực ban | Hệ thống tự động gửi cảnh báo (alert) qua SMS và app nội bộ đến nhân viên trực ban CNTT. | Tự động |
| 2 | Đánh giá mức độ nghiêm trọng | Trực ban CNTT | Phân loại P1 (nghiêm trọng — ảnh hưởng toàn bộ), P2 (ảnh hưởng một phần), P3 (nhỏ). | 15 phút |
| 3 | Kích hoạt nhóm ứng cứu | Trưởng CNTT / Phó GĐ trực ban | Gọi điện nhóm ứng cứu sự cố theo quy mô. P1: kích hoạt toàn bộ Crisis Management Team. | 30 phút |
| 4 | Khắc phục sự cố | Nhóm CNTT | Triển khai giải pháp: restart dịch vụ, rollback phiên bản, chuyển tải sang server dự phòng. | 1–4 giờ |
| 5 | Thông báo kênh dự phòng | Phòng Marketing / Hotline | Thông báo KH về sự cố và thời gian khắc phục dự kiến qua website, mạng xã hội. | 30 phút sau phát hiện |
| 6 | Xác nhận khôi phục và kiểm tra | Nhóm CNTT + GĐ Chi nhánh | Kiểm tra toàn diện hệ thống sau khi khôi phục. Đảm bảo không có dữ liệu bị mất hoặc sai. | 1 giờ sau khắc phục |
| 7 | Báo cáo sự cố | Trưởng CNTT | Lập báo cáo sự cố (Incident Report) trong 24 giờ: nguyên nhân, thời gian ảnh hưởng, biện pháp phòng ngừa. | 24 giờ sau |


## Hồ sơ / Tài liệu cần thiết

- Nhật ký sự cố (Incident Log)
- Danh sách liên lạc nhóm ứng cứu (luôn cập nhật)
- Hướng dẫn phục hồi thảm họa (Disaster Recovery Playbook)

## Ngoại lệ và Xử lý đặc biệt

Sự cố an ninh mạng (cyber attack): kích hoạt ngay Kế hoạch Ứng phó An ninh Mạng, cô lập hệ thống bị ảnh hưởng, báo cáo NHNN trong 2 giờ.

## Căn cứ pháp lý

Thông tư 09/2020/TT-NHNN về an toàn thông tin hệ thống ngân hàng; Luật An ninh mạng 2018.
