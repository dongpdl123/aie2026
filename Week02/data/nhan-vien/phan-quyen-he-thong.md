# Phân quyền Hệ thống Nội bộ — Ngân hàng VietFinance

> Mã văn bản: VF-IT-ACCESS-2025-02 | Phòng ban: CNTT & Bảo mật

---

## Ma trận phân quyền theo chức vụ

### Hệ thống Core Banking (T24)

| Chức năng | GDV | KSV | CVTD | TP/PP | GĐ CN | Hội sở |
|---|:---:|:---:|:---:|:---:|:---:|:---:|
| Xem thông tin KH | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Tạo/sửa CIF | ✅ | ✅ | ❌ | ✅ | ✅ | ✅ |
| Duyệt mở tài khoản | ❌ | ✅ | ❌ | ✅ | ✅ | ✅ |
| Xem lịch sử giao dịch | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Tra soát giao dịch | ❌ | ✅ | ❌ | ✅ | ✅ | ✅ |
| Hạch toán thủ công | ❌ | ❌ | ❌ | ❌ | ✅ | ✅ |
| Phong tỏa tài khoản | ❌ | ✅ | ❌ | ✅ | ✅ | ✅ |

> GDV: Giao dịch viên | KSV: Kiểm soát viên | CVTD: Chuyên viên Tín dụng  
> TP/PP: Trưởng/Phó Phòng | GĐ CN: Giám đốc Chi nhánh

### Hệ thống Tín dụng (LMS)

| Chức năng | CVTD | TP Tín dụng | GĐ CN | Ban Tín dụng HS |
|---|:---:|:---:|:---:|:---:|
| Nhập hồ sơ vay | ✅ | ✅ | ✅ | ✅ |
| Thẩm định & đề xuất | ✅ | ✅ | ✅ | ✅ |
| Phê duyệt ≤ 500 triệu | ❌ | ✅ | ✅ | ✅ |
| Phê duyệt 500 triệu – 2 tỷ | ❌ | ❌ | ✅ | ✅ |
| Phê duyệt 2 – 5 tỷ | ❌ | ❌ | ✅ (2 người ký) | ✅ |
| Phê duyệt > 5 tỷ | ❌ | ❌ | ❌ | ✅ |
| Giải ngân | ❌ | ✅ | ✅ | ✅ |
| Cơ cấu nợ | ❌ | ❌ | ✅ | ✅ |
| Xóa nợ | ❌ | ❌ | ❌ | ✅ (Hội đồng) |

### Hệ thống CRM

| Chức năng | GDV | CVKH | TP | GĐ CN |
|---|:---:|:---:|:---:|:---:|
| Xem hồ sơ KH | ✅ | ✅ | ✅ | ✅ |
| Tạo ticket khiếu nại | ✅ | ✅ | ✅ | ✅ |
| Đóng ticket | ❌ | ✅ | ✅ | ✅ |
| Xem báo cáo chi nhánh | ❌ | ❌ | ✅ | ✅ |
| Export dữ liệu KH | ❌ | ❌ | ❌ | ✅ (có log) |

---

## Quy định bảo mật thông tin truy cập

### Mật khẩu hệ thống
- Độ dài tối thiểu: **12 ký tự**, gồm chữ hoa, chữ thường, số, ký tự đặc biệt
- Thay đổi bắt buộc: mỗi **90 ngày**
- Không tái sử dụng 10 mật khẩu gần nhất
- Khóa tài khoản sau **5 lần nhập sai liên tiếp**

### Làm việc từ xa (Remote Access)
- Bắt buộc dùng **VPN VietFinance** khi truy cập hệ thống từ ngoài văn phòng
- Xác thực đa yếu tố (MFA): **bắt buộc** với tất cả chức vụ từ CVTD trở lên
- Không được phép truy cập hệ thống từ thiết bị cá nhân chưa đăng ký

### Nguyên tắc "Cần biết" (Need-to-Know)
- Nhân viên chỉ được truy cập thông tin cần thiết cho công việc được giao
- Truy cập thông tin KH của chi nhánh khác phải có phê duyệt của Trưởng phòng và ghi log
- **Cấm tuyệt đối:** Copy/chụp màn hình dữ liệu KH, gửi ra ngoài hệ thống email nội bộ

### Log & Audit
- Mọi thao tác trên hệ thống đều được ghi log với timestamp và IP
- Log được lưu trữ **5 năm**
- Audit định kỳ mỗi **6 tháng** bởi Phòng Kiểm toán Nội bộ

---

## Quy trình cấp/thu hồi quyền truy cập

### Nhân viên mới
1. Phòng nhân sự gửi yêu cầu cấp quyền → Phòng CNTT (Ticket IT)
2. Phòng CNTT tạo tài khoản trong vòng **1 ngày làm việc**
3. Gửi thông tin đăng nhập qua email mã hóa
4. Nhân viên bắt buộc đổi mật khẩu trong lần đăng nhập đầu tiên

### Thay đổi vị trí / Thăng chức
- Phòng nhân sự thông báo Phòng CNTT trong vòng **3 ngày** trước ngày hiệu lực
- Quyền cũ bị thu hồi, quyền mới được cấp đúng ngày hiệu lực

### Nhân viên nghỉ việc
- **Ngay lập tức** (trong 2 giờ làm việc) khóa toàn bộ tài khoản khi nhận thông báo từ HR
- Không chờ đến ngày cuối cùng làm việc
