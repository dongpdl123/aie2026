# LW03 — Demo Embeddings, RAG & Agent cho Nhân viên Ngân hàng

## Mục tiêu

Project này là tài liệu học tập và demo thực hành, giúp nhân viên ngân hàng hiểu và ứng dụng các khái niệm cốt lõi của AI hiện đại:

1. **Embeddings** — cách biến văn bản (quy định, hợp đồng, FAQ nội bộ) thành vector số để máy tính hiểu được ngữ nghĩa.
2. **RAG (Retrieval-Augmented Generation)** — cách kết hợp cơ sở dữ liệu nội bộ với LLM để trả lời câu hỏi chính xác, có trích dẫn nguồn, không hallucinate.
3. **ReAct Agent** — AI agent tự suy luận (Reason) và hành động (Act) theo vòng lặp, tự chọn công cụ phù hợp để giải quyết vấn đề.
4. **Reflection Agent** — pattern 2 agent đối thoại vòng lặp: một agent sinh output, một agent review và phản hồi cho đến khi đạt chất lượng (hoặc hết giới hạn vòng).
5. **Multi-Agent Phân tán** — kiến trúc 3 agent chuyên biệt (BĐS, HKD, Supervisor) mỗi agent là một FastAPI service độc lập, giao tiếp qua HTTP; kết hợp Reflection + Vision + RAG.

Đối tượng học viên: nhân viên ngân hàng không có nền tảng kỹ thuật sâu — ưu tiên giải thích bằng ví dụ thực tế từ lĩnh vực tài chính/ngân hàng.

## Stack kỹ thuật

| Thành phần       | Thư viện                                                        |
| ---------------- | --------------------------------------------------------------- |
| Embedding models | `langchain-huggingface`                                         |
| Vector store     | `chromadb`, `langchain-chroma`                                  |
| LLM              | `anthropic` (Claude), `openai`, `google-generativeai`, `ollama` |
| Orchestration    | `langchain` 1.x, `langgraph` 1.x                                |
| UI demo          | `gradio`                                                        |
| Notebooks        | `jupyterlab`                                                    |
| Môi trường       | Python 3.13, `.venv`                                            |

## Cấu trúc thực tế

```
LW03/
├── notebooks/
│   ├── 01_keyword_retrieval_demo.ipynb         # Keyword search cơ bản
│   ├── 02_embeddings.ipynb                     # Embeddings + visualize t-SNE (data2/)
│   ├── 03_simple_RAG.ipynb                     # RAG chatbot với Gradio (data2/)
│   ├── 04_chain_lcel_credit_analysis.ipynb     # LCEL chain phân tích tín dụng (data/tin-dung/)
│   ├── 05_speech_to_text_groq.ipynb            # STT với Groq Whisper + so sánh model
│   ├── 06_react_agent_sales_assistant.ipynb    # ReAct Agent: Audio → STT → Agent → RAG
│   ├── 07_reflection_agent.ipynb               # Reflection Agent: RM soạn tờ trình ↔ Trưởng phòng review
│   ├── 08_reflection_agent_hkd.ipynb           # Reflection Agent nâng cao: 2 nguồn thu, tool tính số, RAG
│   ├── 09_multiagent_credit_appraisal.ipynb    # Multi-Agent phân tán: 3 agent (BĐS+HKD+Supervisor) qua FastAPI
│   └── vector_db/                              # ChromaDB (build từ bài 02, dùng lại bài 03, 06, 08)
├── audio/                                      # File audio demo (cho bài 06)
│   ├── 01 SoDienThoai.mp3                      # KH đề cập số điện thoại
│   └── 02 NhuCau.mp3                           # KH nói về nhu cầu tài chính
├── data/
│   ├── san-pham/, lai-suat/, quy-dinh/, quy-trinh/, faq/, nhan-vien/, khach-hang/
│   └── tin-dung/                               # Hồ sơ thẩm định tín dụng (cho bài 04)
│       ├── thuc_pham_xanh_viet.md              # SME tốt: DSCR 2.11, D/E 0.79, CR 2.25
│       ├── van_tai_tien_phat.md                # SME theo dõi: DSCR 1.20, D/E 0.60, CR 1.12
│       └── xay_dung_phu_hung.md               # SME rủi ro cao: DSCR 0.78, D/E 3.60, CR 0.76
├── Anh/                                        # Ảnh thực địa site visit (bài 09)
│   ├── BepCoLinh01–04.jpg                      # 4 ảnh thực của quán Bếp Cô Linh
│   └── metadata.json                           # GPS mô phỏng đã trích EXIF (lat/lon per photo)
├── services/                                   # FastAPI services (bài 09)
│   ├── agent01_bds/app.py,agent.py,tools.py    # Agent 01: Thẩm định BĐS (:8001)
│   ├── agent02_hkd/app.py,agent.py,tools.py,vision.py  # Agent 02: HKD + Vision (:8002)
│   └── agent03_supervisor/app.py,agent.py,clients.py   # Agent 03: Supervisor (:8003)
├── data2/                                      # Knowledge base VietBank Ba Đình (80+ files)
│   ├── khach_hang/, nhan_vien/, quy_trinh/, san_pham/
│   └── tham_dinh/                              # Hồ sơ thẩm định tín dụng cá nhân
│       ├── td001_nguyen_minh_tuan.md           # Vay mua nhà 2,5 tỷ — DTI 72,8%, TSBD chưa Sổ hồng (bài 07)
│       ├── td002_nguyen_minh_tuan_hai_nguon_thu.md  # Vay mua nhà 2,5 tỷ — 2 nguồn thu lương+HKD (bài 08)
│       ├── sao_ke_hkd_kh001.json               # Sao kê HKD 12 tháng — dùng bởi tools Python (bài 08)
│       ├── credit_application_kh021.md         # Đơn vay 1,8 tỷ — KH kh021 (bài 09)
│       ├── bds_ocean_park_kh021.md             # Chi tiết BĐS Ocean Park 1 (bài 09)
│       └── sao_ke_hkd_kh021.json               # Sao kê Bếp Cô Linh 12 tháng (bài 09)
├── faq/                                        # FAQ standalone (dùng trong bài 01)
├── requirements.txt
└── Makefile
```

## Danh sách notebooks & nội dung

### Bài 01 — Keyword Retrieval (`01_keyword_retrieval_demo.ipynb`)

Demo tìm kiếm theo từ khóa đơn giản (baseline trước khi có embeddings).

### Bài 02 — Embeddings (`02_embeddings.ipynb`)

- Load 80 file từ `data2/`, chunk, embed bằng `google/embeddinggemma-300m`
- Lưu vào ChromaDB (`vector_db/`)
- Visualize t-SNE 2D/3D với Plotly
- So sánh token count tiktoken vs Anthropic API

### Bài 03 — Simple RAG (`03_simple_RAG.ipynb`)

- Dùng lại vectorstore từ bài 02
- Chain: retriever → system prompt + context → LLM (gpt-4.1-nano hoặc Claude)
- Gradio ChatInterface

### Bài 04 — LCEL Chain Phân tích Tín dụng (`04_chain_lcel_credit_analysis.ipynb`)

**Luồng pipeline cố định:**

```
document (text)
  | extract_prompt | llm | JsonOutputParser()   ← LLM đọc văn bản → JSON 10 trường
  | RunnableLambda(calculate_ratios)             ← Python tính DSCR / D/E / Current Ratio
  | RunnableLambda(evaluate_thresholds)          ← Python xếp loại theo ngưỡng nội bộ
  | RunnableLambda(format_for_summary)           ← Chuẩn bị input cho prompt
  | summary_prompt | llm | StrOutputParser()     ← LLM viết tóm tắt rủi ro
```

**Ngưỡng nội bộ VietBank (giả định):**
| Chỉ số | Tốt | Theo dõi | Rủi ro |
|---|---|---|---|
| DSCR | ≥ 1.25 | 1.0–1.25 | < 1.0 |
| D/E | ≤ 1.50 | 1.50–3.0 | > 3.0 |
| Current Ratio | ≥ 1.50 | 1.0–1.50 | < 1.0 |

LLM: `claude-haiku-4-5-20251001` (đổi sang `claude-sonnet-4-6` nếu cần chất lượng cao hơn).
Kết thúc bằng Gradio UI với 3 example từ `data/tin-dung/`.

### Bài 05 — Speech-to-Text với Groq Whisper (`05_speech_to_text_groq.ipynb`)

- Groq API + `whisper-large-v3-turbo`: transcribe tiếng Việt siêu nhanh (~1s/phút audio)
- Gradio UI với upload file và ghi âm trực tiếp từ mic

### Bài 06 — ReAct Agent Trợ Lý Tư Vấn (`06_react_agent_sales_assistant.ipynb`)

**Kịch bản:** Nhân viên tư vấn gặp khách hàng → hệ thống ghi âm → AI agent tự động hỗ trợ tra cứu và tư vấn.

**Luồng pipeline:**

```
audio/ folder (2 file mp3)
  | Scanner Agent (quét mỗi 3s, lấy từng file)
  | PhoWhisper-large (local STT, fine-tuned cho tiếng Việt)
  | ReAct Agent (Claude Sonnet 4.6 + LangGraph create_agent)
      ├── Tool: lookup_customer_by_phone  → tìm hồ sơ KH theo SĐT trong data2/khach_hang/
      └── Tool: search_knowledge_base     → RAG search ChromaDB (tái dùng vector_db/ từ bài 02)
  | Gradio UI: Log scanner (trái) + ReAct Trace + Lời khuyên (phải)
```

**Điểm thể hiện ReAct reasoning:**

- File 01 (KH đề cập SĐT): agent nhận dạng là số điện thoại, convert chữ → số, gọi `lookup_customer_by_phone`
- File 02 (KH nói nhu cầu): agent nhận dạng là yêu cầu tư vấn, gọi `search_knowledge_base`
- Gradio hiển thị từng bước: Action → Observation → Final Answer

**Stack LangChain 1.x:**

- `from langchain.agents import create_agent` (thay `AgentExecutor` đã bị xóa)
- `from langgraph.prebuilt import create_react_agent` → deprecated, dùng `create_agent`
- Intermediate steps trích từ `result["messages"]` (list `AIMessage` + `ToolMessage`)

### Bài 07 — Reflection Agent Thẩm định Tín dụng (`07_reflection_agent.ipynb`)

**Kịch bản:** RM lập tờ trình thẩm định vay mua nhà → Trưởng phòng review → phản hồi bổ sung → RM sửa lại → lặp đến khi phê duyệt hoặc hết vòng.

**Luồng Reflection Agent:**

```
START
  → rm_agent      (LLM — soạn/chỉnh sửa tờ trình thẩm định)
  → reviewer_agent (LLM — review, ra quyết định: PHÊ DUYỆT / YÊU CẦU BỔ SUNG)
  → [PHÊ DUYỆT hoặc round >= max_rounds] → END
  → [YÊU CẦU BỔ SUNG] → rm_agent  (vòng lặp)
```

**Dữ liệu:**
- Input hồ sơ KH: `data2/khach_hang/kh001_nguyen_minh_tuan.md`
- Input thẩm định: `data2/tham_dinh/td001_nguyen_minh_tuan.md` (DTI 72,8% vượt ngưỡng → tạo conflict thực tế)

**Điểm kỹ thuật quan trọng:**
- `AppraisalState` dùng `Annotated[list[dict], operator.add]` để append lịch sử thay vì ghi đè
- Routing dùng string matching (`"PHÊ DUYỆT" in feedback`) — logic tool, không gọi LLM thêm
- Giới hạn cứng `max_rounds=3` trong state để kiểm soát chi phí API
- LLM wrapper tập trung 1 chỗ — đổi provider chỉ sửa 1 dòng

**Gradio UI:** `gr.Chatbot` hiển thị RM (trái) ↔ Trưởng phòng (phải), slider điều chỉnh số vòng.

### Bài 08 — Reflection Agent Thẩm định 2 Nguồn Thu (`08_reflection_agent_hkd.ipynb`)

**Kịch bản:** KH Nguyễn Minh Tuấn (kh001) xin vay mua nhà 2,5 tỷ — chứng minh 2 nguồn thu (lương FPT + hộ kinh doanh tạp hóa). RM soạn tờ trình → Trưởng phòng **gọi hàm Python tính số liệu thực tế** trên sao kê trước khi phê bình.

**Điểm khác biệt so với bài 07:**

| Bài 07 | Bài 08 |
|---|---|
| 1 nguồn thu (lương) | **2 nguồn thu** (lương + HKD) |
| Reviewer phê bình = LLM reasoning | Reviewer **gọi tool Python** tính số trước |
| Không RAG | **RAG tra chính sách** VietBank (ChromaDB bài 02) |
| Phê bình cảm tính | Phê bình **dựa trên số liệu** |

**4 tools tài chính (Python thuần — không phụ thuộc LLM):**
- `calculate_profit_margin(records)` → biên LN bình quân/min/max
- `calculate_revenue_volatility(records)` → CV (hệ số biến thiên doanh thu)
- `calculate_dscr(income, payment)` → hệ số trả nợ (ngưỡng ≥ 1.25)
- `calculate_dti(income, payment)` → tỷ lệ nợ/thu nhập (ngưỡng ≤ 70%)

**Stress test:** Reviewer luôn so sánh hệ số quy đổi HKD 55% (RM đề xuất) với 40% (thận trọng hơn) để kiểm tra DTI/DSCR ở cả 2 kịch bản.

**Dữ liệu:**
- Input KH: `data2/khach_hang/kh001_nguyen_minh_tuan.md`
- Input thẩm định: `data2/tham_dinh/td002_nguyen_minh_tuan_hai_nguon_thu.md` *(tạo mới)*
- Sao kê HKD: `data2/tham_dinh/sao_ke_hkd_kh001.json` (12 tháng)

**Gradio UI:** Chatbot 2 cột — hội thoại RM ↔ Trưởng phòng (trái) + bảng số liệu tools (phải).

### Bài 09 — Multi-Agent Credit Appraisal (`09_multiagent_credit_appraisal.ipynb`)

**Kịch bản:** KH Phạm Thị Bích Hằng xin vay 1,8 tỷ mua căn hộ — chứng minh 2 nguồn thu: (1) cho thuê căn hộ Ocean Park 1, (2) quán ăn Bếp Cô Linh tại 16 Quang Trung, Hà Đông.

**Điểm khác biệt so với bài 07/08:**

| Bài 07/08 | Bài 09 |
|---|---|
| 1–2 agent trong 1 process | **3 agent phân tán** (mỗi agent = FastAPI service) |
| Không vision | **Claude Vision** phân tích ảnh thực địa |
| Không GPS | **GPS từ EXIF** (trích tại backend, không từ pixel) |
| Supervisor chỉ là logic | **Agent 03 Supervisor** orchestrate qua HTTP |

**Kiến trúc:**
```
Agent 03 (:8003) → [HTTP POST] → Agent 01 BĐS (:8001)
                 → [HTTP POST] → Agent 02 HKD (:8002)
```
Trong notebook demo: gọi in-process (không cần server). Đổi sang HTTP bằng `USE_HTTP_MODE=true`.

**Agent 01 — BĐS (services/agent01_bds/):**
- Tools: `search_bds_market_price`, `calculate_ltv`, `estimate_rental_yield`, `compare_declared_vs_market`
- Reflection: Chuyên viên Định giá ↔ Kiểm soát viên BĐS

**Agent 02 — HKD (services/agent02_hkd/):**
- Sub-agents: Claude Vision (4 ảnh Bếp Cô Linh) + GPS verification
- Tools Python: `calculate_monthly_profit`, `calculate_revenue_volatility`, `calculate_dscr`, `calculate_dti`
- Reflection: Chuyên viên RM ↔ Kiểm soát Rủi ro Tín dụng

**Agent 03 — Supervisor (services/agent03_supervisor/):**
- Parse credit application (LLM) → gọi Agent 01 → gọi Agent 02 → tổng hợp
- Reflection: Chuyên viên Tổng hợp ↔ Hội đồng Tín dụng
- `clients.py`: smart dispatcher (in-process hoặc HTTP)

**Dữ liệu:**
- KH: `data2/khach_hang/kh021_pham_thi_bich_hang.md`
- Credit application: `data2/tham_dinh/credit_application_kh021.md`
- BĐS: `data2/tham_dinh/bds_ocean_park_kh021.md` (Ocean Park 1, 65.3m², 3.6 tỷ)
- Sao kê HKD: `data2/tham_dinh/sao_ke_hkd_kh021.json` (12 tháng, ~98.5tr DT bình quân)
- Ảnh thực: `Anh/BepCoLinh01–04.jpg` + `Anh/metadata.json` (GPS mô phỏng EXIF)

**Gradio UI:** 3 tab: BĐS / HKD+Vision / Tổng hợp — mỗi tab có reflection trace riêng.

## Lệnh thường dùng

```bash
# Cài môi trường
make install

# Mở Jupyter Lab để xem/chạy notebooks
make lab

# Chạy app demo
make app
```

## Nguyên tắc khi phát triển

- Ví dụ phải gắn với nghiệp vụ ngân hàng: tra cứu lãi suất, quy định tín dụng, FAQ dịch vụ khách hàng, văn bản nội bộ.
- Giải thích trực quan trước, code sau — học viên cần hiểu WHY trước khi đọc code.
- Mỗi notebook là một bài học độc lập, có thể chạy từ đầu đến cuối mà không cần context từ bài khác.
- Không dùng dữ liệu khách hàng thật — chỉ dùng dữ liệu mẫu/fictitious.
- Ưu tiên model chạy local.

## Biến môi trường

Xem file `.env` (không commit). Cần có:

```
ANTHROPIC_API_KEY=...
OPENAI_API_KEY=...
GOOGLE_API_KEY=...
GROQ_API_KEY=...      # Dùng cho bài 05 (Groq Whisper)
HF_TOKEN=...          # Dùng cho HuggingFace models (PhoWhisper, v.v.)
```

## Ghi chú kỹ thuật quan trọng

### LangChain 1.x (breaking changes so với 0.x)

- `AgentExecutor` và `create_tool_calling_agent` đã bị xóa
- Thay bằng: `from langchain.agents import create_agent` (wrapper của LangGraph)
- Agent invoke: `agent.invoke({"messages": [("human", text)]})` → trả `{"messages": [...]}`
- Trích intermediate steps: lọc `AIMessage` có `tool_calls` và `ToolMessage` tương ứng

### Gradio 6.x

- `theme` phải đặt trong `launch()`, không phải `Blocks()` constructor
- Streaming generator (`yield`) hoạt động tốt cho real-time UI update

### PhoWhisper-large (vinai)

- Load: `hf_pipeline("automatic-speech-recognition", model="vinai/PhoWhisper-large")`
- Inference: `pipe(path, return_timestamps=True, generate_kwargs={"task": "transcribe", "language": "vietnamese"})`
- Warning `SuppressTokensLogitsProcessor` là bình thường, không ảnh hưởng kết quả

### Bài 09 — Multi-Agent & Vision

**GPS từ EXIF (bài 09):**
- Vision API nhận ảnh dưới dạng pixel (base64) — không đọc được EXIF metadata
- GPS phải trích tại backend bằng `PIL` / `piexif` / `exifread` TRước khi gửi ảnh
- Trong demo: GPS lưu trong `Anh/metadata.json` (mô phỏng đã trích sẵn)
- Agent Vision chỉ mô tả nội dung ảnh; GPS đi kèm như text context riêng

**FastAPI Services (bài 09):**
- Mỗi agent = 1 FastAPI app, chạy: `uvicorn services.agent0X_xxx.app:app --port 800X`
- `clients.py` (Agent 03): smart dispatcher — `USE_HTTP_MODE=true` → gọi qua HTTP
- In-process mode (default) dùng trực tiếp trong notebook, không cần server

**Distributed Agent pattern:**
- Agent 03 không import trực tiếp Agent 01/02 khi `USE_HTTP_MODE=true`
- Chỉ cần URL: `AGENT01_URL=http://...` và `AGENT02_URL=http://...` trong env
- Thể hiện điểm sư phạm: "agent không cần cùng một máy tính"
