# data2 — Bộ dữ liệu mẫu Ngân hàng VietBank

Bộ dữ liệu mô phỏng hệ thống tri thức nội bộ của **VietBank Chi nhánh Hà Nội - Ba Đình**, phục vụ xây dựng và kiểm thử các ứng dụng AI (chatbot, RAG, agent) trong lĩnh vực ngân hàng.

---

## Cấu trúc thư mục

```
data2/
├── khach_hang/     # Hồ sơ khách hàng cá nhân (20 hồ sơ)
├── nhan_vien/      # Hồ sơ nhân viên & phân quyền (20 hồ sơ)
├── quy_trinh/      # Quy trình nghiệp vụ ngân hàng (20 quy trình)
└── san_pham/       # Danh mục sản phẩm dịch vụ (20 sản phẩm)
```

---

## Mô tả các thư mục

### `khach_hang/` — Hồ sơ khách hàng

Mỗi file (`kh001_*.md` → `kh020_*.md`) chứa:
- Thông tin cá nhân: họ tên, ngày sinh, CMND/CCCD, địa chỉ, liên hệ
- Thông tin tài chính: nghề nghiệp, thu nhập, điểm tín dụng nội bộ
- Sản phẩm đang sử dụng tại ngân hàng
- Ghi chú của chuyên viên quan hệ khách hàng

### `nhan_vien/` — Hồ sơ nhân viên

Mỗi file (`nv001_*.md` → `nv020_*.md`) chứa:
- Thông tin cơ bản: mã NV, chức danh, phòng ban, chi nhánh
- Trách nhiệm chính và phạm vi công việc
- Năng lực & chuyên môn, bằng cấp, chứng chỉ
- Bảng quyền hạn phê duyệt theo loại giao dịch và hạn mức
- Lịch sử công tác

### `quy_trinh/` — Quy trình nghiệp vụ

Mỗi file (`qt001_*.md` → `qt020_*.md`) chứa:
- Thông tin quy trình: mã, phòng ban chủ trì, phiên bản, SLA
- Bảng các bước thực hiện chi tiết (người thực hiện, hoạt động, thời gian)
- Hồ sơ/tài liệu cần thiết
- Xử lý ngoại lệ và các trường hợp đặc biệt
- Căn cứ pháp lý (Thông tư NHNN, Luật liên quan)

Danh sách quy trình tiêu biểu:

| Mã | Tên quy trình |
|---|---|
| QT-TK-001 | Mở tài khoản thanh toán cá nhân |
| QT-VY-002 | Xét duyệt vay cá nhân |
| QT-KN-003 | Xử lý khiếu nại |
| QT-GN-004 | Giải ngân vay mua nhà |
| QT-TK-005 | Thanh lý hợp đồng tiết kiệm |
| ... | *(15 quy trình khác)* |

### `san_pham/` — Danh mục sản phẩm

Mỗi file (`sp001_*.md` → `sp020_*.md`) chứa:
- Thông tin tổng quan: mã sản phẩm, phân loại, đối tượng khách hàng
- Đặc điểm sản phẩm: điều kiện, lãi suất, kỳ hạn, hạn mức
- Lợi ích nổi bật
- Ghi chú nghiệp vụ nội bộ

Danh mục sản phẩm bao gồm:

| Nhóm | Sản phẩm tiêu biểu |
|---|---|
| Tiền gửi | Tiết kiệm có kỳ hạn, Tiết kiệm online, Tiết kiệm tích lũy |
| Tín dụng | Vay mua nhà, Vay mua ô tô, Vay tiêu dùng tín chấp, Vay SXKD, Vay nông nghiệp |
| Thẻ | Thẻ tín dụng Visa Platinum, MasterCard World, Thẻ ghi nợ Visa Gold |
| Thanh toán | Tài khoản thanh toán, Internet Banking, Chuyển tiền SWIFT, LC quốc tế |
| Đầu tư & bảo hiểm | Bảo hiểm nhân thọ liên kết, Bảo hiểm tài sản, Trái phiếu doanh nghiệp |
| Dịch vụ VIP | Quản lý tài sản VIP, Bảo lãnh ngân hàng, Kiều hối |

---

## Quy ước đặt tên file

```
{loai}{stt}_{ho_ten_hoac_ten_quy_trinh}.md

Ví dụ:
  kh001_nguyen_minh_tuan.md
  nv001_nguyen_van_an.md
  qt001_mo_tai_khoan_ca_nhan.md
  sp001_tiet_kiem_co_dinh.md
```

- `kh` = khách hàng, `nv` = nhân viên, `qt` = quy trình, `sp` = sản phẩm
- Số thứ tự 3 chữ số (`001`–`020`)

---

## Mục đích sử dụng

Bộ dữ liệu này được thiết kế để:

- **RAG (Retrieval-Augmented Generation):** Làm knowledge base cho chatbot ngân hàng
- **Kiểm thử Agent:** Mô phỏng các tình huống tra cứu thông tin KH, NV, sản phẩm, quy trình
- **Fine-tuning / Few-shot:** Tạo prompt mẫu cho các tác vụ ngân hàng
- **Demo / Trình diễn:** Dữ liệu thực tế hóa các bài demo AI trong lĩnh vực tài chính

> Lưu ý: Toàn bộ dữ liệu là **hư cấu**, không liên quan đến bất kỳ cá nhân hay tổ chức thực tế nào.
