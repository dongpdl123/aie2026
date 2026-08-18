# Quy trình: Quy trình Bảo mật và Bảo vệ Dữ liệu Khách hàng

## Thông tin chung

| Trường | Nội dung |
|---|---|
| Mã quy trình | QT-BMTT-001 |
| Phòng ban chủ trì | Phòng CNTT / Phòng Tuân thủ |
| Phiên bản | 2.0 (Cập nhật 01/2025 — Luật PDPD 2024) |
| SLA | Thông báo vi phạm dữ liệu: trong 72 giờ kể từ khi phát hiện |

## Các bước thực hiện

| Bước | Hoạt động | Người thực hiện | Mô tả | Thời gian |
|---|---|---|---|---|
| 1 | Thu thập dữ liệu có kiểm soát | Tất cả nhân viên | Chỉ thu thập dữ liệu cá nhân đúng mục đích và có sự đồng ý của KH. Không lưu trữ dữ liệu nhạy cảm không cần thiết. | Luôn luôn |
| 2 | Phân quyền truy cập | Phòng CNTT | Phân quyền tối thiểu theo vai trò (Role-Based Access Control). Nhân viên chỉ xem dữ liệu cần cho công việc. | Khi cấp quyền |
| 3 | Mã hóa dữ liệu | Hệ thống CNTT | Mã hóa dữ liệu tại chỗ (at rest) và khi truyền (in transit) theo chuẩn AES-256 và TLS 1.3. | Luôn luôn |
| 4 | Giám sát truy cập bất thường | Hệ thống SIEM (Security Information and Event Management) | Giám sát 24/7. Cảnh báo tự động khi phát hiện truy cập bất thường. | Real-time |
| 5 | Phản hồi yêu cầu của chủ thể dữ liệu | Phòng Tuân thủ / DVKH | KH có quyền: xem, sửa, xóa, hạn chế xử lý dữ liệu của mình. Phản hồi trong 30 ngày. | Khi có yêu cầu |
| 6 | Xử lý vi phạm dữ liệu | CISO + Ban Giám đốc | Đánh giá mức độ, ngăn chặn rò rỉ, thông báo cơ quan có thẩm quyền và KH bị ảnh hưởng trong 72 giờ. | Khi có vi phạm |


## Hồ sơ / Tài liệu cần thiết

- Chính sách Bảo vệ Dữ liệu Cá nhân (công khai)
- Nhật ký truy cập hệ thống lưu tối thiểu 6 tháng
- Đánh giá tác động bảo vệ dữ liệu (DPIA) cho hệ thống mới

## Ngoại lệ và Xử lý đặc biệt

Chia sẻ dữ liệu với cơ quan Nhà nước theo yêu cầu pháp lý: thực hiện không cần đồng ý của KH nhưng phải có văn bản chính thức.

## Căn cứ pháp lý

Nghị định 13/2023/NĐ-CP về bảo vệ dữ liệu cá nhân; Luật An ninh mạng 2018; ISO 27001.
