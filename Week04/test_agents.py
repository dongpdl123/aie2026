#!/usr/bin/env python3
"""
test_agents.py — Kiểm tra API của 3 agent services (Bài 09)
─────────────────────────────────────────────────────────────
Cách dùng:
    # Kiểm tra health (không cần services chạy):
    python test_agents.py --health

    # Test Agent 01 BĐS (cần agent01 đang chạy):
    python test_agents.py --agent 1

    # Test Agent 02 HKD (cần agent02 đang chạy):
    python test_agents.py --agent 2

    # Test Agent 03 Supervisor full flow (cần cả 3 agents):
    python test_agents.py --agent 3

    # Test tất cả:
    python test_agents.py --all

Khởi động services trước khi test:
    make agent01   # Terminal 1
    make agent02   # Terminal 2
    make agent03   # Terminal 3
"""

import argparse
import json
import sys
import time
from pathlib import Path

import httpx

# ── Cấu hình ────────────────────────────────────────────────────────────────
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data2"
ANH_DIR  = BASE_DIR / "Anh"

AGENT01_URL = "http://localhost:8001"
AGENT02_URL = "http://localhost:8002"
AGENT03_URL = "http://localhost:8003"

TIMEOUT = 180.0  # seconds — LLM calls cần thời gian

# ── Màu terminal ─────────────────────────────────────────────────────────────
GREEN  = "\033[92m"
RED    = "\033[91m"
YELLOW = "\033[93m"
BLUE   = "\033[94m"
BOLD   = "\033[1m"
RESET  = "\033[0m"

def ok(msg):    print(f"{GREEN}✅ {msg}{RESET}")
def fail(msg):  print(f"{RED}❌ {msg}{RESET}")
def info(msg):  print(f"{BLUE}ℹ️  {msg}{RESET}")
def warn(msg):  print(f"{YELLOW}⚠️  {msg}{RESET}")
def header(msg): print(f"\n{BOLD}{BLUE}{'─'*60}\n{msg}\n{'─'*60}{RESET}")


# ── Load dữ liệu test ────────────────────────────────────────────────────────

def load_test_data() -> dict:
    bds_info   = (DATA_DIR / "tham_dinh" / "bds_ocean_park_kh021.md").read_text(encoding="utf-8")
    app_text   = (DATA_DIR / "tham_dinh" / "credit_application_kh021.md").read_text(encoding="utf-8")

    with open(DATA_DIR / "tham_dinh" / "sao_ke_hkd_kh021.json", encoding="utf-8") as f:
        sao_ke = json.load(f)

    photo_paths = [
        str(ANH_DIR / "BepCoLinh01.jpg"),
        str(ANH_DIR / "BepCoLinh02.jpg"),
        str(ANH_DIR / "BepCoLinh03.jpg"),
        str(ANH_DIR / "BepCoLinh04.jpg"),
    ]
    existing_photos = [p for p in photo_paths if Path(p).exists()]

    return {
        "bds_info": bds_info,
        "credit_application": app_text + "\n\n---\n\n" + bds_info,
        "financial_records": sao_ke["monthly_records"],
        "photo_paths": existing_photos,
        "metadata_path": str(ANH_DIR / "metadata.json"),
    }


# ── Health checks ─────────────────────────────────────────────────────────────

def check_health(url: str, name: str) -> bool:
    try:
        r = httpx.get(f"{url}/health", timeout=5.0)
        if r.status_code == 200:
            ok(f"{name} ({url}/health) — {r.json()}")
            return True
        else:
            fail(f"{name} trả về status {r.status_code}")
            return False
    except httpx.ConnectError:
        fail(f"{name} — Không kết nối được tới {url}")
        warn("    → Chạy service trước: make agent01 / agent02 / agent03")
        return False
    except Exception as e:
        fail(f"{name} — {e}")
        return False


def cmd_health():
    header("HEALTH CHECK — 3 Agent Services")
    results = [
        check_health(AGENT01_URL, "Agent 01 BĐS "),
        check_health(AGENT02_URL, "Agent 02 HKD "),
        check_health(AGENT03_URL, "Agent 03 Sup "),
    ]
    up = sum(results)
    print(f"\n{BOLD}Tổng: {up}/3 services đang chạy{RESET}")
    if up == 0:
        warn("Chạy tất cả: make agents")
    elif up < 3:
        warn("Khởi động service còn thiếu (xem ở trên)")


# ── Test Agent 01 ──────────────────────────────────────────────────────────────

def test_agent01():
    header("TEST AGENT 01 — Thẩm định Bất động sản")
    data = load_test_data()

    payload = {
        "property_info": data["bds_info"],
        "loan_amount_vnd": 1_800_000_000,
        "max_rounds": 1,  # 1 vòng để test nhanh
    }

    info(f"POST {AGENT01_URL}/analyze")
    info(f"  property_info: {len(payload['property_info'])} ký tự")
    info(f"  loan_amount_vnd: {payload['loan_amount_vnd']:,.0f} VNĐ")
    info(f"  max_rounds: {payload['max_rounds']}")
    print()

    t0 = time.time()
    try:
        r = httpx.post(f"{AGENT01_URL}/analyze", json=payload, timeout=TIMEOUT)
        elapsed = time.time() - t0

        if r.status_code == 200:
            result = r.json()
            ok(f"Response trong {elapsed:.1f}s | Status HTTP: 200")
            print()

            # Kiểm tra các trường
            _assert("status" in result,         "Có trường 'status'")
            _assert("valuation_report" in result,"Có trường 'valuation_report'")
            _assert(len(result.get("valuation_report","")) > 100, "valuation_report không rỗng")
            _assert("review_history" in result,  "Có trường 'review_history'")
            _assert(len(result.get("review_history",[])) >= 1, "review_history ≥ 1 entry")
            _assert("rounds_completed" in result,"Có trường 'rounds_completed'")

            print(f"\n{BOLD}📊 Kết quả:{RESET}")
            print(f"   status          : {result['status']}")
            print(f"   rounds_completed: {result['rounds_completed']}")
            print(f"   review_history  : {len(result['review_history'])} entries")
            fa = result.get("final_assessment", {})
            if fa:
                print(f"   LTV             : {fa.get('ltv_pct')}%")
                print(f"   Rental yield    : {fa.get('rental_yield_pct')}%")

            print(f"\n{BOLD}📄 Valuation report (500 ký tự đầu):{RESET}")
            print(result["valuation_report"][:500])

        else:
            fail(f"HTTP {r.status_code}: {r.text[:300]}")

    except httpx.ConnectError:
        fail(f"Không kết nối được tới {AGENT01_URL}")
        warn("→ Chạy trước: make agent01")
    except httpx.TimeoutException:
        fail(f"Timeout sau {TIMEOUT}s")


# ── Test Agent 02 ──────────────────────────────────────────────────────────────

def test_agent02():
    header("TEST AGENT 02 — Thẩm định Hộ kinh doanh + Vision")
    data = load_test_data()

    business_info = """Bếp Cô Linh, 16 Quang Trung, Hà Đông, Hà Nội
Doanh thu ~98.5tr/tháng | Lợi nhuận ~28tr/tháng | Hệ số quy đổi RM: 55%
Giấy ĐKKD: HĐ-2019-4872 | Mã số thuế: 0109872341"""

    payload = {
        "business_info": business_info,
        "financial_records": data["financial_records"],
        "photo_paths": data["photo_paths"],
        "metadata_path": data["metadata_path"],
        "monthly_debt_payment_vnd": 15_700_000,
        "rm_conversion_factor_pct": 55.0,
        "max_rounds": 1,
    }

    info(f"POST {AGENT02_URL}/analyze")
    info(f"  financial_records: {len(payload['financial_records'])} tháng")
    info(f"  photo_paths: {len(payload['photo_paths'])} ảnh")
    info(f"  metadata_path: {payload['metadata_path']}")
    info(f"  max_rounds: {payload['max_rounds']}")
    print()

    t0 = time.time()
    try:
        r = httpx.post(f"{AGENT02_URL}/analyze", json=payload, timeout=TIMEOUT)
        elapsed = time.time() - t0

        if r.status_code == 200:
            result = r.json()
            ok(f"Response trong {elapsed:.1f}s | Status HTTP: 200")
            print()

            _assert("status" in result,          "Có trường 'status'")
            _assert("appraisal_report" in result, "Có trường 'appraisal_report'")
            _assert(len(result.get("appraisal_report","")) > 100, "appraisal_report không rỗng")
            _assert("review_history" in result,   "Có trường 'review_history'")
            _assert(len(result.get("review_history",[])) >= 1,    "review_history ≥ 1 entry")

            print(f"\n{BOLD}📊 Kết quả:{RESET}")
            print(f"   status          : {result['status']}")
            print(f"   rounds_completed: {result['rounds_completed']}")
            fa = result.get("final_assessment", {})
            if fa:
                print(f"   DSCR            : {fa.get('dscr')}")
                print(f"   DTI             : {fa.get('dti_pct')}%")
                print(f"   GPS match       : {fa.get('location_match')}")

            print(f"\n{BOLD}📄 Appraisal report (500 ký tự đầu):{RESET}")
            print(result["appraisal_report"][:500])

        else:
            fail(f"HTTP {r.status_code}: {r.text[:300]}")

    except httpx.ConnectError:
        fail(f"Không kết nối được tới {AGENT02_URL}")
        warn("→ Chạy trước: make agent02")
    except httpx.TimeoutException:
        fail(f"Timeout sau {TIMEOUT}s")


# ── Test Agent 03 ──────────────────────────────────────────────────────────────

def test_agent03():
    header("TEST AGENT 03 — Supervisor Full Orchestration")
    data = load_test_data()

    payload = {
        "credit_application": data["credit_application"],
        "financial_records":  data["financial_records"],
        "photo_paths":        data["photo_paths"],
        "metadata_path":      data["metadata_path"],
        "max_rounds": 1,
    }

    info(f"POST {AGENT03_URL}/appraise")
    info(f"  credit_application: {len(payload['credit_application'])} ký tự")
    info(f"  financial_records : {len(payload['financial_records'])} tháng")
    info(f"  photo_paths       : {len(payload['photo_paths'])} ảnh")
    info(f"  max_rounds        : {payload['max_rounds']}")
    info(f"  (Agent 03 sẽ tự gọi Agent 01 và Agent 02 qua HTTP)")
    print()

    t0 = time.time()
    try:
        r = httpx.post(f"{AGENT03_URL}/appraise", json=payload, timeout=TIMEOUT)
        elapsed = time.time() - t0

        if r.status_code == 200:
            result = r.json()
            ok(f"Response trong {elapsed:.1f}s | Status HTTP: 200")
            print()

            _assert("status" in result,          "Có trường 'status'")
            _assert("synthesis_report" in result, "Có trường 'synthesis_report'")
            _assert(len(result.get("synthesis_report","")) > 100, "synthesis_report không rỗng")
            _assert("final_decision" in result,   "Có trường 'final_decision'")
            _assert("real_estate_result" in result,"Có trường 'real_estate_result'")
            _assert("business_result" in result,   "Có trường 'business_result'")

            print(f"\n{BOLD}📊 Kết quả tổng hợp:{RESET}")
            print(f"   final_decision  : {result['final_decision']}")
            print(f"   risk_level      : {result['risk_level']}")
            print(f"   combined_income : {result.get('combined_income_vnd',0)/1e6:.1f} triệu/tháng")
            print(f"   combined_dscr   : {result.get('combined_dscr',0):.3f}")
            print(f"   combined_dti    : {result.get('combined_dti_pct',0):.1f}%")

            bds = result.get("real_estate_result", {})
            hkd = result.get("business_result", {})
            print(f"\n   Agent 01 status : {bds.get('status', 'N/A')}")
            print(f"   Agent 02 status : {hkd.get('status', 'N/A')}")

            print(f"\n{BOLD}📄 Synthesis report (500 ký tự đầu):{RESET}")
            print(result["synthesis_report"][:500])

        else:
            fail(f"HTTP {r.status_code}: {r.text[:300]}")

    except httpx.ConnectError:
        fail(f"Không kết nối được tới {AGENT03_URL}")
        warn("→ Cần cả 3 services: make agents")
    except httpx.TimeoutException:
        fail(f"Timeout sau {TIMEOUT}s")


# ── Test tools trực tiếp (không cần server) ───────────────────────────────────

def test_tools():
    header("TEST TOOLS — Python (không cần server)")

    # Agent 01 tools
    print(f"\n{BOLD}Agent 01 Tools:{RESET}")
    try:
        from services.agent01_bds.tools import (
            search_bds_market_price, calculate_ltv,
            estimate_rental_yield, compare_declared_vs_market,
        )
        market = search_bds_market_price("Ocean Park 1", 65.3)
        _assert(market["price_per_sqm_min_trieu"] > 0, "search_bds_market_price() trả về giá hợp lệ")

        ltv = calculate_ltv(3_600_000_000, 1_800_000_000)
        _assert(abs(ltv["ltv_pct"] - 50.0) < 0.1, f"calculate_ltv() = {ltv['ltv_pct']}% (kỳ vọng ~50%)")

        yield_data = estimate_rental_yield(65.3, 3_600_000_000, 13_000_000)
        _assert(yield_data["gross_yield_pct"] > 0, f"estimate_rental_yield() = {yield_data['gross_yield_pct']}%")

        cmp = compare_declared_vs_market(3_600_000_000, market["estimated_value_min_vnd"], market["estimated_value_max_vnd"])
        _assert("verdict" in cmp, f"compare_declared_vs_market(): {cmp['verdict'][:50]}")
    except ImportError as e:
        warn(f"Import lỗi (cần chạy từ thư mục LW03): {e}")

    # Agent 02 tools
    print(f"\n{BOLD}Agent 02 Tools:{RESET}")
    try:
        from services.agent02_hkd.tools import (
            calculate_monthly_profit, calculate_revenue_volatility,
            calculate_dscr, calculate_dti,
        )
        with open(DATA_DIR / "tham_dinh" / "sao_ke_hkd_kh021.json", encoding="utf-8") as f:
            records = json.load(f)["monthly_records"]

        profit = calculate_monthly_profit(records)
        _assert(profit["avg_monthly_profit_vnd"] > 0, f"calculate_monthly_profit() = {profit['avg_monthly_profit_vnd']/1e6:.1f}tr/tháng")

        vol = calculate_revenue_volatility(records)
        _assert(vol["cv_pct"] > 0, f"calculate_revenue_volatility() CV = {vol['cv_pct']:.1f}%")

        dscr = calculate_dscr(profit["avg_monthly_profit_vnd"], 15_700_000)
        _assert(dscr["dscr"] > 0, f"calculate_dscr() = {dscr['dscr']:.3f}")

        dti = calculate_dti(profit["avg_monthly_profit_vnd"], 15_700_000)
        _assert(0 < dti["dti_pct"] < 200, f"calculate_dti() = {dti['dti_pct']:.1f}%")
    except ImportError as e:
        warn(f"Import lỗi: {e}")


# ── Helper ─────────────────────────────────────────────────────────────────────

_pass_count = 0
_fail_count = 0

def _assert(condition: bool, label: str):
    global _pass_count, _fail_count
    if condition:
        ok(label)
        _pass_count += 1
    else:
        fail(label)
        _fail_count += 1


def print_summary():
    total = _pass_count + _fail_count
    if total == 0:
        return
    print(f"\n{BOLD}{'─'*60}")
    if _fail_count == 0:
        print(f"{GREEN}PASSED: {_pass_count}/{total}{RESET}")
    else:
        print(f"{RED}FAILED: {_fail_count}/{total} | PASSED: {_pass_count}/{total}{RESET}")
    print(f"{BOLD}{'─'*60}{RESET}")


# ── Main ───────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="Test API của 3 agent services — Bài 09 LW03",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""Ví dụ:
  python test_agents.py --health          # Chỉ kiểm tra services còn sống không
  python test_agents.py --tools           # Test Python tools (không cần server)
  python test_agents.py --agent 1         # Test Agent 01 BĐS
  python test_agents.py --agent 2         # Test Agent 02 HKD + Vision
  python test_agents.py --agent 3         # Test Agent 03 Supervisor (cần cả 3)
  python test_agents.py --all             # Test tất cả (tools + 3 agents)
        """
    )
    parser.add_argument("--health", action="store_true", help="Kiểm tra health tất cả services")
    parser.add_argument("--tools",  action="store_true", help="Test Python tools (không cần server)")
    parser.add_argument("--agent",  type=int, choices=[1,2,3], help="Test agent cụ thể (1/2/3)")
    parser.add_argument("--all",    action="store_true", help="Test tất cả")

    args = parser.parse_args()

    if len(sys.argv) == 1:
        parser.print_help()
        return

    if args.health or args.all:
        cmd_health()

    if args.tools or args.all:
        test_tools()

    if args.agent == 1 or args.all:
        test_agent01()

    if args.agent == 2 or args.all:
        test_agent02()

    if args.agent == 3 or args.all:
        test_agent03()

    print_summary()


if __name__ == "__main__":
    main()
