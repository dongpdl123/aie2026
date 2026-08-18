# Quy trình: Quy trình Chi trả Kiều hối Quốc tế

## Thông tin chung

| Trường | Nội dung |
|---|---|
| Mã quy trình | QT-TTQT-002 |
| Phòng ban chủ trì | Phòng Thanh toán Quốc tế / Quầy Giao dịch |
| Phiên bản | 3.1 (Cập nhật 04/2025) |
| SLA | Western Union / MoneyGram: chi trả ngay trong ngày; Chuyển khoản SWIFT: 1–3 ngày làm việc |

## Các bước thực hiện

| Bước | Hoạt động | Người thực hiện | Mô tả | Thời gian |
|---|---|---|---|---|
| 1 | Nhận lệnh kiều hối | Hệ thống / GDV | Nhận thông báo kiều hối từ hệ thống đối tác (Western Union, SWIFT, Remitly...) hoặc từ ngân hàng đại lý. | Tự động / Real-time |
| 2 | Xác thực người nhận | Giao dịch viên | Yêu cầu CCCD/Hộ chiếu. Đối chiếu họ tên, số CCCD với thông tin trên lệnh chuyển tiền. | 5 phút |
| 3 | Kiểm tra AML | Hệ thống AML + GDV | Quét tên người nhận qua danh sách trừng phạt. Đánh giá mức độ rủi ro giao dịch. | Tự động |
| 4 | Tính tỷ giá và số tiền VNĐ | Hệ thống core banking | Áp dụng tỷ giá mua vào thời điểm giao dịch. Thông báo số tiền VNĐ cho KH. | Tự động |
| 5 | Xác nhận giao dịch | GDV + KH | KH xác nhận số tiền và ký vào chứng từ lĩnh tiền. In biên lai. | 5 phút |
| 6 | Chi trả tiền mặt hoặc chuyển khoản | GDV / Hệ thống | Chi tiền mặt tại quầy hoặc chuyển thẳng vào tài khoản của người nhận. | 5 phút |
| 7 | Báo cáo giao dịch | Hệ thống / Phòng TTQT | Ghi nhận giao dịch vào sổ theo dõi kiều hối. Báo cáo NHNN theo quy định. | Tự động |


## Hồ sơ / Tài liệu cần thiết

- CCCD/Hộ chiếu người nhận
- Mã giao dịch kiều hối (MTCN/Reference number) do người gửi cung cấp

## Ngoại lệ và Xử lý đặc biệt

Kiều hối >5.000 USD hoặc nghi ngờ rửa tiền: yêu cầu KH khai báo mục đích sử dụng và có thể trì hoãn chi trả để điều tra AML.

## Căn cứ pháp lý

Thông tư 39/2011/TT-NHNN về kiều hối; Nghị định 70/2014/NĐ-CP về quản lý ngoại hối; Luật PCRT 2022.
