# Quy trình: Quy trình Chấm điểm Tín dụng Cá nhân (Credit Scoring)

## Thông tin chung

| Trường | Nội dung |
|---|---|
| Mã quy trình | QT-TD-003 |
| Phòng ban chủ trì | Phòng Quản lý Rủi ro / Hệ thống CNTT |
| Phiên bản | 5.0 (Cập nhật 01/2025 — tích hợp AI/ML) |
| SLA | Tự động: dưới 5 phút; Xét duyệt tay: 1–2 ngày |

## Các bước thực hiện

| Bước | Hoạt động | Người thực hiện | Mô tả | Thời gian |
|---|---|---|---|---|
| 1 | Thu thập dữ liệu đầu vào | Hệ thống CRM + CNTT | Thu thập: thông tin nhân thân, thu nhập, lịch sử giao dịch nội bộ, dữ liệu CIC. | Tự động |
| 2 | Chấm điểm 12 tiêu chí | Mô hình AI (Gradient Boosting) | 12 tiêu chí: tuổi, thu nhập, nghề nghiệp, thời gian làm việc, CIC score, DTI, LTV, số sp đang dùng, lịch sử trả nợ nội bộ, tài sản bảo đảm, vùng địa lý, hành vi giao dịch. | < 5 giây |
| 3 | Phân loại nhóm rủi ro | Hệ thống | A (> 800): Rủi ro thấp — Duyệt tự động; B (650–800): Rủi ro trung bình — Duyệt thủ công; C (< 650): Rủi ro cao — Từ chối hoặc yêu cầu TSBD. | Tự động |
| 4 | Báo cáo kết quả | Hệ thống → Chuyên viên TD | Xuất báo cáo scorecard chi tiết gửi chuyên viên tín dụng phụ trách. | Tự động |
| 5 | Xét duyệt bổ sung (nếu cần) | Chuyên viên TD + Trưởng phòng | Đối với nhóm B: Chuyên viên review thêm và quyết định dựa trên 'common sense'. | 1–2 ngày |


## Hồ sơ / Tài liệu cần thiết

- Không cần hồ sơ bổ sung — tự động lấy dữ liệu từ CIC và hệ thống nội bộ

## Ngoại lệ và Xử lý đặc biệt

Khách hàng mới hoàn toàn (không có lịch sử): chấm điểm khởi điểm 500 (nhóm B), yêu cầu thêm TSBD.

## Căn cứ pháp lý

Quyết định 1150/QĐ-NHNN 2023 về hệ thống xếp hạng tín dụng nội bộ; GDPR/PDP về bảo vệ dữ liệu cá nhân trong chấm điểm tự động.
