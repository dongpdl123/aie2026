# Knowledge Base — Ngân hàng VietFinance (Dữ liệu Giả lập)

> Dữ liệu này hoàn toàn là **hư cấu**, được tạo ra phục vụ mục đích demo và đào tạo RAG.  
> Không sử dụng cho mục đích thương mại hoặc tư vấn tài chính thực tế.

---

## Cấu trúc thư mục

```
data/
├── san-pham/                         # Mô tả các sản phẩm ngân hàng
│   ├── tiet-kiem.md                  # Tiết kiệm (có kỳ hạn, không kỳ hạn, tích lũy, ngoại tệ)
│   ├── vay-ca-nhan.md                # Vay mua nhà, tiêu dùng, tín chấp, hộ kinh doanh
│   ├── the-tin-dung.md               # 3 loại thẻ tín dụng, phí, cách tính lãi, rút tiền mặt
│   └── tai-khoan-doanh-nghiep.md     # Tài khoản SME, payroll, L/C, ngoại hối
│
├── lai-suat/                         # Bảng lãi suất theo kỳ
│   └── bang-lai-suat-q2-2026.md      # Lãi suất huy động & cho vay Q2/2026 (đầy đủ)
│
├── quy-dinh/                         # Quy định & chính sách nội bộ
│   ├── chinh-sach-khy-khach-hang.md  # Chính sách KYC, AML, phân loại rủi ro, báo cáo STR
│   └── quy-dinh-the-chap-tai-san.md  # Tỷ lệ cho vay theo loại TSĐB, thẩm định, xử lý nợ xấu
│
├── quy-trinh/                        # Quy trình nghiệp vụ từng bước
│   ├── mo-tai-khoan-thanh-toan.md    # Step-by-step tại quầy + eKYC, phí, xử lý sự cố
│   └── quy-trinh-xu-ly-khieu-nai.md  # SLA, phân loại P1–P4, thẩm quyền, cải tiến
│
├── faq/                              # Câu hỏi thường gặp
│   ├── faq-tai-khoan-va-the.md       # Tài khoản, thẻ ATM, thẻ tín dụng, bảo mật OTP
│   ├── faq-vay-von-tin-dung.md       # Điều kiện vay, thẩm định, CIC, nhóm nợ 1–5
│   └── faq-chuyen-tien-thanh-toan.md # Phí chuyển tiền, chuyển nhầm, VietQR, NFC
│
├── nhan-vien/                        # Dữ liệu nhân sự nội bộ
│   ├── danh-sach-nhan-vien.md        # Toàn bộ nhân viên CN Hà Nội (4 phòng ban, Ban GĐ)
│   ├── ho-so-nhan-vien.md            # Hồ sơ chi tiết 4 nhân viên (GDV, CVTD, CVKH, GĐ)
│   └── phan-quyen-he-thong.md        # Ma trận quyền truy cập core banking, LMS, CRM
│
└── khach-hang/                       # Hồ sơ khách hàng mẫu
    ├── ho-so-khach-hang-ca-nhan.md   # 4 KH cá nhân: Gold, Standard, Rủi ro TB, Priority
    └── ho-so-khach-hang-doanh-nghiep.md  # 3 DN: SME tốt, SME có rủi ro, startup tiềm năng
```

---

## Mô tả các nhân vật & thực thể chính

### Nhân viên tiêu biểu

| Mã | Tên | Vai trò | Điểm nổi bật |
|---|---|---|---|
| VF-HN-000 | Trương Quang Vinh | Giám đốc CN Hà Nội | Thẩm quyền phê duyệt tín dụng đến 5 tỷ |
| VF-HN-003 | Lê Thị Hương | Giao dịch viên Senior | CSAT 4.7/5, NV xuất sắc Q4/2025 |
| VF-HN-012 | Đinh Văn Khải | Chuyên viên Tín dụng | Quản lý 48,5 tỷ dư nợ, NPL 0,8% |
| VF-HN-021 | Nguyễn Hải Đăng | Chuyên viên KH Doanh nghiệp | Quản lý 125 tỷ dư nợ doanh nghiệp |

### Khách hàng cá nhân tiêu biểu

| Mã | Tên | Phân loại | Điểm nổi bật |
|---|---|---|---|
| KH-CN-2019-001 | Nguyễn Văn An | Gold | Vay mua nhà 1,25 tỷ, lịch sử tốt |
| KH-CN-2021-004 | Trần Thị Bích Ngọc | Standard | Vay tín chấp 45 triệu, từng khiếu nại |
| KH-CN-2020-078 | Lê Minh Hoàng | Gold — Rủi ro TB | Nợ nhóm 2, hộ kinh doanh VLXD |
| KH-CN-2017-002 | Phạm Thu Hà | Priority Banking | Tổng tài sản ~4,5 tỷ tại VietFinance |

### Khách hàng doanh nghiệp tiêu biểu

| Mã | Tên | Phân loại | Điểm nổi bật |
|---|---|---|---|
| KH-DN-2020-015 | Thực phẩm Xanh Việt | SME Cấp A | Dư nợ 19,7 tỷ, không có lịch sử chậm trả |
| KH-DN-2022-041 | Vận tải Tiến Phát | SME Cấp B — Rủi ro | Nợ nhóm 2, đang tái cấu trúc |
| KH-DN-2023-098 | EduSmart | SME Tiềm năng | Startup EdTech tăng trưởng 65%, đang xin cấp hạn mức |

---

## Gợi ý sử dụng trong RAG Demo

### Câu hỏi test đơn giản (1 tài liệu)
- "Lãi suất tiết kiệm 12 tháng hiện tại là bao nhiêu?"
- "Điều kiện mở thẻ tín dụng Platinum là gì?"
- "Phí rút tiền ATM liên ngân hàng là bao nhiêu?"
- "Nhân viên VF-HN-012 phụ trách mảng gì?"

### Câu hỏi test tổng hợp (nhiều tài liệu)
- "So sánh lợi ích của tiết kiệm có kỳ hạn và vay cầm cố sổ tiết kiệm"
- "Tôi muốn vay mua nhà, cần chuẩn bị gì và lãi suất hiện tại là bao nhiêu?"
- "Khách hàng Lê Minh Hoàng có tình hình tín dụng như thế nào và rủi ro gì cần lưu ý?"
- "Chuyên viên tín dụng có quyền phê duyệt khoản vay bao nhiêu?"
- "Công ty Thực phẩm Xanh Việt đang dùng những dịch vụ gì tại VietFinance?"

### Câu hỏi test phân tích rủi ro (nâng cao)
- "Liệt kê các khách hàng đang có nợ nhóm 2 hoặc cao hơn"
- "Nhân viên nào có thể phê duyệt khoản vay 3 tỷ mà không cần Hội sở?"
- "Đối với công ty EduSmart, những điểm rủi ro nào cần xem xét khi cấp tín dụng?"

### Câu hỏi test không có trong knowledge base (negative test)
- "Ngân hàng có bán bảo hiểm nhân thọ không?" *(không có tài liệu về bảo hiểm)*
- "Cổ phiếu VietFinance có giá bao nhiêu?" *(không có thông tin thị trường)*
- "Lương của Giám đốc Trương Quang Vinh là bao nhiêu?" *(không có dữ liệu lương)*
