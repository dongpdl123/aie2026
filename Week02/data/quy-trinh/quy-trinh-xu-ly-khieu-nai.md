# Quy trình Xử lý Khiếu nại Khách hàng — Ngân hàng VietFinance

> **Mã quy trình:** VF-OP-COMPLAINT-002  
> **Phiên bản:** 2.4  
> **Áp dụng cho:** Tất cả điểm giao dịch và kênh dịch vụ

---

## 1. Các kênh tiếp nhận khiếu nại

| Kênh | Địa chỉ / Số liên hệ | Thời gian |
|---|---|---|
| Hotline | 1800 1234 (miễn phí) | 24/7 |
| Email | support@vietfinance.vn | Trả lời trong 24h làm việc |
| Tại quầy giao dịch | Tất cả chi nhánh/phòng giao dịch | Giờ làm việc |
| App VietFinance | Mục "Phản ánh & Góp ý" | 24/7 |
| Thư bưu chính | Trụ sở chính: 123 Đường Tài Chính, Q.1, TP.HCM | |

---

## 2. Phân loại khiếu nại

### 2.1 Theo mức độ ưu tiên

| Mức | Loại khiếu nại | SLA xử lý |
|---|---|---|
| **P1 - Khẩn cấp** | Mất tiền, giao dịch trái phép, thẻ bị đánh cắp | 4 giờ làm việc |
| **P2 - Cao** | Sai số dư, không nhận được tiền chuyển đến | 1 ngày làm việc |
| **P3 - Trung bình** | Phí bị tính sai, lãi suất không đúng | 3 ngày làm việc |
| **P4 - Thông thường** | Góp ý dịch vụ, phản ánh thái độ nhân viên | 7 ngày làm việc |

### 2.2 Theo loại dịch vụ

- Khiếu nại giao dịch thẻ (ATM, POS, online)
- Khiếu nại chuyển khoản / thanh toán
- Khiếu nại lãi suất, phí dịch vụ
- Khiếu nại dịch vụ tín dụng (vay vốn)
- Khiếu nại tiết kiệm, đầu tư
- Khiếu nại thái độ phục vụ

---

## 3. Quy trình xử lý

```
Tiếp nhận → Ghi nhận → Phân loại → Điều tra → Phản hồi → Đóng case
   Ngay       15 phút    30 phút    Theo SLA    Theo SLA    Sau khi KH xác nhận
```

### Bước 1: Tiếp nhận & Ghi nhận
- Nhập thông tin vào hệ thống CRM (ticket ID tự động)
- Thông báo ngay cho khách hàng: **"Chúng tôi đã ghi nhận khiếu nại của Quý khách, mã số [ticket ID]"**
- Với P1: thông báo ngay và chuyển cho cấp giám sát trong vòng 15 phút

### Bước 2: Điều tra
Nhân viên phụ trách cần:
- Tra cứu lịch sử giao dịch liên quan trên core banking
- Liên hệ bộ phận nghiệp vụ liên quan (thẻ, chuyển tiền, tín dụng...)
- Thu thập bằng chứng: log giao dịch, camera ATM, biên lai...

### Bước 3: Phán quyết & Hoàn trả
Nếu lỗi thuộc về ngân hàng:
- Hoàn trả số tiền trong vòng **1 ngày làm việc** sau khi có phán quyết
- Cộng thêm lãi tương ứng thời gian tiền bị khóa/thiếu
- Gửi thư xin lỗi chính thức (mẫu VF-FORM-SORRY-001)

Nếu không có lỗi thuộc về ngân hàng:
- Giải thích rõ ràng, cung cấp bằng chứng
- Hướng dẫn khách hàng các kênh khiếu nại tiếp theo nếu không đồng ý

### Bước 4: Đóng case
- Case chỉ được đóng khi khách hàng xác nhận đã giải quyết xong
- Nếu không liên hệ được KH sau 3 ngày, case được đóng tự động nhưng vẫn lưu hồ sơ

---

## 4. Thẩm quyền xử lý

| Cấp | Thẩm quyền |
|---|---|
| GDV / Chuyên viên CSKH | Giải quyết khiếu nại P3, P4 thông thường |
| Trưởng nhóm / Kiểm soát viên | Khiếu nại P2, hoặc P3/P4 phức tạp |
| Giám đốc Chi nhánh | Khiếu nại P1, phán quyết hoàn trả > 10 triệu VNĐ |
| Phòng Dịch vụ KH Hội sở | Khiếu nại vượt thẩm quyền chi nhánh, khiếu nại lên Ngân hàng Nhà nước |

---

## 5. Báo cáo & Cải tiến

- Hàng tuần: Báo cáo thống kê khiếu nại gửi Giám đốc Chi nhánh
- Hàng tháng: Phân tích nguyên nhân gốc rễ, đề xuất cải tiến quy trình
- Chỉ số theo dõi:
  - **CSAT** (Customer Satisfaction Score): Mục tiêu ≥ 4,2/5
  - **FCR** (First Contact Resolution): Mục tiêu ≥ 70%
  - **SLA Adherence**: Mục tiêu ≥ 95%

---

## 6. Khiếu nại lên cơ quan nhà nước

Nếu khách hàng không đồng ý với kết quả giải quyết của VietFinance, họ có quyền:

1. Khiếu nại lên **Ngân hàng Nhà nước Việt Nam** – Chi nhánh tỉnh/thành phố
2. Khiếu nại lên **Cục Cạnh tranh và Bảo vệ người tiêu dùng** (Bộ Công Thương)
3. Khởi kiện ra **Tòa án nhân dân** theo quy định pháp luật

VietFinance có nghĩa vụ hợp tác đầy đủ với các cơ quan điều tra trong vòng 10 ngày làm việc kể từ khi nhận được yêu cầu.
