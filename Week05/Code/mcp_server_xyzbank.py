#!/usr/bin/env python3
"""
MCP Server XYZBank — Demo Model Context Protocol cho nghiệp vụ ngân hàng.

Chạy standalone (Streamable HTTP trên cổng 8765):
    python mcp_server_xyzbank.py

Endpoint MCP: http://127.0.0.1:8765/mcp

Kết nối từ notebook qua streamable-http transport (xem 11_mcp_agent.ipynb).

Khả năng:
  Tools    : lookup_customer, search_products, get_process, calculate_loan
  Resources: xyzbank://products, xyzbank://customer/{customer_id}
  Prompts  : loan_consultation, credit_appraisal
"""

import json
import math
from pathlib import Path
from mcp.server.fastmcp import FastMCP

# ─── Setup ───────────────────────────────────────────────────────────────────

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data2"

MCP_HOST = "127.0.0.1"
MCP_PORT = 8765

mcp = FastMCP(
    name="XYZBank Assistant",
    instructions=(
        "Bạn là trợ lý AI cho XYZBank Chi nhánh Ba Đình. "
        "Sử dụng các tools để tra cứu thông tin khách hàng, sản phẩm, quy trình "
        "và tính toán tài chính. Luôn trả lời bằng tiếng Việt."
    ),
    host=MCP_HOST,
    port=MCP_PORT,
)


# ─── TOOLS ───────────────────────────────────────────────────────────────────


@mcp.tool()
def lookup_customer(customer_id: str) -> str:
    """
    Tra cứu hồ sơ khách hàng theo mã KH.

    Args:
        customer_id: Mã khách hàng, ví dụ "kh001", "kh005", "kh021"

    Returns:
        Toàn bộ hồ sơ khách hàng dưới dạng Markdown, bao gồm thông tin cá nhân,
        tài chính, sản phẩm đang sử dụng và ghi chú của chuyên viên.
    """
    cid = customer_id.lower().strip()
    if not cid.startswith("kh"):
        cid = f"kh{cid}"

    kh_dir = DATA_DIR / "khach_hang"

    # Exact prefix match
    for f in sorted(kh_dir.glob("*.md")):
        if f.stem.startswith(cid):
            return f.read_text(encoding="utf-8")

    # Match by number only (e.g. "1" → "kh001")
    digits = "".join(c for c in cid if c.isdigit())
    if digits:
        padded = f"kh{digits.zfill(3)}"
        for f in sorted(kh_dir.glob("*.md")):
            if f.stem.startswith(padded):
                return f.read_text(encoding="utf-8")

    available = [f.stem for f in sorted(kh_dir.glob("*.md"))[:5]]
    return (
        f"❌ Không tìm thấy khách hàng '{customer_id}'.\n"
        f"Ví dụ mã có sẵn: {', '.join(available)} ..."
    )


@mcp.tool()
def search_products(query: str) -> str:
    """
    Tìm kiếm sản phẩm ngân hàng XYZBank phù hợp với nhu cầu khách hàng.

    Args:
        query: Mô tả nhu cầu hoặc từ khóa, ví dụ:
               "vay mua nhà", "thẻ tín dụng", "tiết kiệm online",
               "bảo hiểm nhân thọ", "vay ô tô"

    Returns:
        Thông tin chi tiết các sản phẩm phù hợp (lãi suất, điều kiện, hạn mức...).
    """
    q = query.lower()
    sp_dir = DATA_DIR / "san_pham"

    keyword_map = {
        "vay mua nhà": ["sp004"],
        "vay nhà": ["sp004"],
        "nhà ở": ["sp004"],
        "vay ô tô": ["sp016"],
        "ô tô": ["sp016"],
        "xe hơi": ["sp016"],
        "tiêu dùng": ["sp005"],
        "tín chấp": ["sp005"],
        "sản xuất kinh doanh": ["sp006"],
        "kinh doanh": ["sp006"],
        "hkd": ["sp006"],
        "tiết kiệm cố định": ["sp001"],
        "tiết kiệm online": ["sp002"],
        "tiết kiệm tích lũy": ["sp003"],
        "tiết kiệm": ["sp001", "sp002", "sp003"],
        "visa platinum": ["sp007"],
        "mastercard": ["sp008"],
        "thẻ ghi nợ": ["sp009"],
        "thẻ tín dụng": ["sp007", "sp008"],
        "thẻ": ["sp007", "sp008", "sp009"],
        "tài khoản thanh toán": ["sp010"],
        "bảo hiểm nhân thọ": ["sp011"],
        "bảo hiểm tài sản": ["sp012"],
        "bảo hiểm": ["sp011", "sp012"],
        "lc": ["sp013"],
        "thanh toán quốc tế": ["sp013", "sp014"],
        "swift": ["sp014"],
        "internet banking": ["sp015"],
        "banking online": ["sp015"],
        "nông nghiệp": ["sp019"],
        "trái phiếu": ["sp020"],
        "vip": ["sp018"],
        "bảo lãnh": ["sp017"],
    }

    matched = set()
    for kw, codes in keyword_map.items():
        if kw in q:
            matched.update(codes)

    if not matched:
        # Return summary list of all products
        lines = ["🔍 Không khớp từ khóa. Danh sách sản phẩm XYZBank:\n"]
        for f in sorted(sp_dir.glob("*.md")):
            first = f.read_text(encoding="utf-8").split("\n")[0]
            name = first.replace("# Sản phẩm:", "").replace("#", "").strip()
            lines.append(f"- **{f.stem}**: {name}")
        return "\n".join(lines)

    results = []
    for code in sorted(matched):
        for f in sp_dir.glob(f"{code}_*.md"):
            results.append(f.read_text(encoding="utf-8"))

    return f"\n\n{'─'*60}\n\n".join(results) if results else "Không tìm thấy sản phẩm phù hợp."


@mcp.tool()
def get_process(process_name: str) -> str:
    """
    Lấy chi tiết quy trình nghiệp vụ của XYZBank.

    Args:
        process_name: Tên quy trình, mã, hoặc từ khóa, ví dụ:
                      "mở tài khoản", "xét duyệt vay", "khiếu nại",
                      "giải ngân", "qt001", "qt002"

    Returns:
        Chi tiết quy trình: các bước, hồ sơ cần thiết, thời gian xử lý, căn cứ pháp lý.
    """
    name = process_name.lower().strip()
    qt_dir = DATA_DIR / "quy_trinh"

    # Direct code match: "qt001", "qt-tk-001", etc.
    if name.startswith("qt"):
        code = name.replace("-", "").replace("_", "")[:5]
        for f in sorted(qt_dir.glob("*.md")):
            if f.stem.startswith(code):
                return f.read_text(encoding="utf-8")

    keyword_map = {
        "mở tài khoản cá nhân": "qt001",
        "mở tài khoản": "qt001",
        "tài khoản cá nhân": "qt001",
        "xét duyệt vay": "qt002",
        "vay cá nhân": "qt002",
        "khiếu nại": "qt003",
        "giải ngân": "qt004",
        "vay mua nhà": "qt004",
        "tiết kiệm": "qt005",
        "thanh lý": "qt005",
        "thẻ tín dụng": "qt006",
        "phát hành thẻ": "qt006",
        "chấm điểm": "qt007",
        "tín dụng cá nhân": "qt007",
        "nợ xấu": "qt008",
        "kiểm soát nội bộ": "qt009",
        "phòng chống rửa tiền": "qt010",
        "aml": "qt010",
        "đào tạo nhân viên": "qt011",
        "nhân viên mới": "qt011",
        "báo cáo nhnn": "qt012",
        "nhnn": "qt012",
        "kiểm toán nội bộ": "qt013",
        "kiểm toán": "qt013",
        "thanh toán quốc tế": "qt014",
        "lc": "qt014",
        "tài sản bảo đảm": "qt015",
        "tsbd": "qt015",
        "bảo mật": "qt016",
        "ngoài giờ": "qt017",
        "giao dịch ngoài giờ": "qt017",
        "đánh giá hiệu suất": "qt018",
        "kpi": "qt018",
        "tài khoản doanh nghiệp": "qt019",
        "doanh nghiệp": "qt019",
        "kiều hối": "qt020",
        "chuyển tiền kiều hối": "qt020",
    }

    for kw, code in keyword_map.items():
        if kw in name:
            for f in sorted(qt_dir.glob(f"{code}_*.md")):
                return f.read_text(encoding="utf-8")

    # Full-text search fallback
    for f in sorted(qt_dir.glob("*.md")):
        content = f.read_text(encoding="utf-8")
        if name in content.lower():
            return content

    available = [f.stem for f in sorted(qt_dir.glob("*.md"))]
    return (
        f"❌ Không tìm thấy quy trình '{process_name}'.\n"
        f"Danh sách có sẵn: {', '.join(available)}"
    )


@mcp.tool()
def calculate_loan(
    principal: float,
    annual_rate_percent: float,
    years: int,
) -> dict:
    """
    Tính toán khoản vay theo phương thức trả góp đều hàng tháng (annuity).

    Args:
        principal: Số tiền vay (VNĐ), ví dụ 2500000000 (2,5 tỷ)
        annual_rate_percent: Lãi suất năm (%), ví dụ 7.5
        years: Thời hạn vay (năm), ví dụ 20

    Returns:
        dict với: monthly_payment, total_payment, total_interest,
                  interest_ratio_percent, summary, lịch trả nợ 12 tháng đầu
    """
    r = annual_rate_percent / 100 / 12  # lãi suất tháng
    n = years * 12  # tổng số kỳ

    if r == 0:
        monthly = principal / n
    else:
        monthly = principal * r * (1 + r) ** n / ((1 + r) ** n - 1)

    total_payment = monthly * n
    total_interest = total_payment - principal

    # Lịch trả nợ 12 tháng đầu
    schedule = []
    balance = principal
    for i in range(1, 13):
        interest_payment = balance * r
        principal_payment = monthly - interest_payment
        balance -= principal_payment
        schedule.append(
            {
                "tháng": i,
                "trả_hàng_tháng": round(monthly),
                "gốc": round(principal_payment),
                "lãi": round(interest_payment),
                "dư_nợ_còn_lại": round(max(balance, 0)),
            }
        )

    return {
        "số_tiền_vay": principal,
        "lãi_suất_năm_%": annual_rate_percent,
        "thời_hạn_năm": years,
        "tổng_số_kỳ": n,
        "trả_góp_hàng_tháng": round(monthly),
        "tổng_tiền_phải_trả": round(total_payment),
        "tổng_lãi": round(total_interest),
        "tỷ_lệ_lãi_%": round(total_interest / principal * 100, 1),
        "lịch_12_tháng_đầu": schedule,
        "tóm_tắt": (
            f"Vay {principal / 1_000_000:.0f} triệu VNĐ, lãi suất {annual_rate_percent}%/năm, "
            f"thời hạn {years} năm → trả góp {monthly / 1_000_000:.2f} triệu/tháng. "
            f"Tổng lãi: {total_interest / 1_000_000:.0f} triệu VNĐ "
            f"({total_interest / principal * 100:.1f}% số tiền vay)."
        ),
    }


# ─── RESOURCES ───────────────────────────────────────────────────────────────


@mcp.resource("xyzbank://products")
def list_all_products() -> str:
    """
    Danh mục toàn bộ sản phẩm dịch vụ của XYZBank Ba Đình,
    phân nhóm theo loại sản phẩm.
    """
    sp_dir = DATA_DIR / "san_pham"
    groups = {
        "💰 Tiền gửi": ["sp001", "sp002", "sp003"],
        "🏠 Tín dụng": ["sp004", "sp005", "sp006", "sp016", "sp019"],
        "💳 Thẻ": ["sp007", "sp008", "sp009"],
        "🌐 Thanh toán & Digital": ["sp010", "sp013", "sp014", "sp015"],
        "📊 Đầu tư & Bảo hiểm": ["sp011", "sp012", "sp020"],
        "⭐ Dịch vụ cao cấp": ["sp017", "sp018"],
    }

    lines = ["# Danh mục sản phẩm XYZBank Chi nhánh Ba Đình\n"]
    for group_name, codes in groups.items():
        lines.append(f"\n## {group_name}")
        for code in codes:
            for f in sorted(sp_dir.glob(f"{code}_*.md")):
                first = f.read_text(encoding="utf-8").split("\n")[0]
                title = first.replace("# Sản phẩm:", "").replace("#", "").strip()
                lines.append(f"- **{code}**: {title}")
    return "\n".join(lines)


@mcp.resource("xyzbank://customer/{customer_id}")
def get_customer_resource(customer_id: str) -> str:
    """Hồ sơ chi tiết khách hàng XYZBank theo mã KH."""
    return lookup_customer(customer_id)


# ─── PROMPTS ─────────────────────────────────────────────────────────────────


@mcp.prompt()
def loan_consultation(customer_id: str = "kh001", loan_amount: str = "2 tỷ VNĐ") -> str:
    """
    Prompt tư vấn vay vốn cho khách hàng XYZBank.
    Dùng khi chuẩn bị cuộc gặp tư vấn với khách hàng.
    """
    return f"""Bạn là chuyên viên tư vấn tín dụng của XYZBank Chi nhánh Ba Đình.

Khách hàng {customer_id} đang có nhu cầu vay khoảng {loan_amount}.

Hãy thực hiện tuần tự các bước sau:
1. Dùng tool `lookup_customer("{customer_id}")` để xem đầy đủ hồ sơ KH
2. Dùng tool `search_products("vay")` để tìm sản phẩm vay phù hợp
3. Dùng tool `calculate_loan(số_tiền, lãi_suất, thời_hạn)` để minh họa khoản góp hàng tháng
4. Tóm tắt lời khuyên: sản phẩm nên chọn, điều kiện cần đáp ứng, rủi ro cần biết

Yêu cầu: Giải thích bằng ngôn ngữ thân thiện, dễ hiểu cho khách hàng phổ thông.
Không dùng thuật ngữ kỹ thuật phức tạp mà không giải thích."""


@mcp.prompt()
def credit_appraisal(customer_id: str = "kh001") -> str:
    """
    Prompt thẩm định tín dụng sơ bộ dành cho cán bộ tín dụng XYZBank.
    Dùng khi cần đánh giá nhanh hồ sơ vay của khách hàng.
    """
    return f"""Bạn là cán bộ thẩm định tín dụng của XYZBank.

Khách hàng {customer_id} vừa nộp hồ sơ xin vay vốn.

Hãy thực hiện đánh giá sơ bộ:
1. `lookup_customer("{customer_id}")` — xem hồ sơ đầy đủ
2. `get_process("xét duyệt vay cá nhân")` — kiểm tra đúng quy trình
3. Đánh giá theo tiêu chí: thu nhập, điểm tín dụng nội bộ, lịch sử giao dịch, tài sản đảm bảo
4. Lập tờ trình kết quả

Định dạng kết quả bắt buộc:
---
**KẾT LUẬN SƠ BỘ**: [Đề xuất phê duyệt / Cần bổ sung hồ sơ / Từ chối]
**Điểm tín dụng**: [số điểm / nhận xét]
**Lý do**: [giải thích chi tiết]
**Điều kiện kèm theo** (nếu phê duyệt): [liệt kê]
**Rủi ro cần lưu ý**: [liệt kê]
---"""


# ─── Entry point ─────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print(f"🚀 XYZBank MCP Server → http://{MCP_HOST}:{MCP_PORT}/mcp")
    mcp.run(transport="streamable-http")
