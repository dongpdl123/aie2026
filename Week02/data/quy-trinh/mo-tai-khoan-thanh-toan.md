# Quy trình Mở Tài khoản Thanh toán — Ngân hàng VietFinance

> **Mã quy trình:** VF-OP-ACCT-001  
> **Phiên bản:** 3.1  
> **Cập nhật lần cuối:** 01/03/2026

---

## 1. Tổng quan

Tài khoản thanh toán (TKTT) là tài khoản cơ bản cho phép khách hàng thực hiện các giao dịch hàng ngày: chuyển tiền, nhận tiền, thanh toán hóa đơn, liên kết thẻ.

**Thời gian xử lý tiêu chuẩn:** 15 – 30 phút tại quầy; tức thời trên app (eKYC).

---

## 2. Kênh mở tài khoản

| Kênh | Điều kiện | Thời gian |
|---|---|---|
| Tại quầy giao dịch | Mọi khách hàng | 15 – 30 phút |
| App VietFinance (eKYC) | Công dân VN từ 18 tuổi, có CCCD gắn chip | 5 – 10 phút |
| Internet Banking | Khách hàng đã có tài khoản, mở tài khoản phụ | Tức thời |

---

## 3. Hồ sơ mở tài khoản tại quầy

### 3.1 Cá nhân

**Bắt buộc:**
- CCCD/CMND còn hiệu lực (bản gốc để đối chiếu)

**Không bắt buộc nhưng nên có:**
- Số điện thoại để kích hoạt SMS Banking / OTP
- Email để nhận sao kê điện tử

### 3.2 Người nước ngoài

- Hộ chiếu còn hiệu lực
- Thị thực nhập cảnh còn hiệu lực **hoặc** Thẻ tạm trú/Thường trú
- Hợp đồng lao động tại Việt Nam (nếu có)

### 3.3 Trẻ em dưới 15 tuổi

- Giấy khai sinh của trẻ
- CCCD của cha/mẹ hoặc người giám hộ hợp pháp
- Giấy ủy quyền quản lý tài khoản (mẫu VF-FORM-007)

---

## 4. Quy trình tại quầy (từng bước)

```
Bước 1: Tiếp nhận hồ sơ
  └─ GDV kiểm tra giấy tờ, đối chiếu với khách hàng
  └─ Scan/chụp CCCD lưu vào CIF

Bước 2: Tra cứu lịch sử
  └─ Tra cứu blacklist AML
  └─ Kiểm tra KH có tài khoản cũ không (tránh trùng lặp)

Bước 3: Nhập liệu hệ thống
  └─ Tạo hồ sơ CIF (nếu KH mới)
  └─ Tạo tài khoản thanh toán trên core banking

Bước 4: Kích hoạt dịch vụ đi kèm
  └─ SMS Banking (mặc định bật)
  └─ Internet Banking (nếu KH yêu cầu)
  └─ Phát hành thẻ ATM/Debit (nếu yêu cầu ngay)

Bước 5: Ký hợp đồng & lưu hồ sơ
  └─ In hợp đồng dịch vụ tài khoản, KH ký 2 bản
  └─ Lưu 1 bản vào hồ sơ giấy, scan 1 bản lên hệ thống

Bước 6: Bàn giao cho khách hàng
  └─ Thông báo số tài khoản, hướng dẫn kích hoạt app
  └─ Cung cấp bảng phí dịch vụ
```

---

## 5. Phí và số dư

| Chỉ tiêu | Mức áp dụng |
|---|---|
| Phí mở tài khoản | Miễn phí |
| Phí duy trì tài khoản | Miễn phí nếu số dư bình quân tháng ≥ 500.000 VNĐ |
| Phí duy trì tài khoản (số dư thấp) | 10.000 VNĐ/tháng |
| Số dư tối thiểu bắt buộc | Không có (nhưng dưới 50.000 VNĐ sẽ mất lãi không kỳ hạn) |
| Phí đóng tài khoản (< 6 tháng) | 50.000 VNĐ |
| Phí đóng tài khoản (≥ 6 tháng) | Miễn phí |

---

## 6. Tài khoản số đẹp (VIP Number)

Khách hàng có thể chọn số tài khoản theo ý muốn trong chương trình "Số tài khoản may mắn":
- Phí: 100.000 – 1.000.000 VNĐ tùy mức độ "đẹp" của số
- Thực hiện tại quầy, không hỗ trợ online

---

## 7. Từ chối mở tài khoản

GDV được phép từ chối mở tài khoản trong các trường hợp:
- Khách hàng trong danh sách đen AML/Sanction
- Giấy tờ không hợp lệ hoặc có dấu hiệu giả mạo
- Khách hàng không hợp tác cung cấp thông tin KYC
- Có căn cứ cho rằng tài khoản mở nhằm mục đích lừa đảo

Khi từ chối, GDV **không được** giải thích lý do cụ thể mà chỉ thông báo không đủ điều kiện và hướng dẫn liên hệ Phòng Tuân thủ nếu KH khiếu nại.

---

## 8. Xử lý sự cố thường gặp

| Sự cố | Xử lý |
|---|---|
| CIF bị trùng | Liên hệ bộ phận IT để merge CIF, không tạo CIF mới |
| CCCD chưa cập nhật trên hệ thống công an | Chấp nhận kèm hồ sơ bổ sung (hộ khẩu hoặc giấy xác nhận địa phương) |
| Khách hàng không có số điện thoại VN | Đăng ký số nước ngoài, cảnh báo có thể ảnh hưởng đến xác thực OTP |
