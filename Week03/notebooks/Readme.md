# LW03 — Demo Embeddings, RAG & Agent cho Nhân viên Ngân hàng

## Mục tiêu

Project này là tài liệu học tập và demo thực hành, giúp nhân viên ngân hàng hiểu và ứng dụng các khái niệm cốt lõi của AI hiện đại:

1. **Embeddings** — cách biến văn bản (quy định, hợp đồng, FAQ nội bộ) thành vector số để máy tính hiểu được ngữ nghĩa.
2. **RAG (Retrieval-Augmented Generation)** — cách kết hợp cơ sở dữ liệu nội bộ với LLM để trả lời câu hỏi chính xác, có trích dẫn nguồn, không hallucinate.
3. **ReAct Agent** — AI agent tự suy luận (Reason) và hành động (Act) theo vòng lặp, tự chọn công cụ phù hợp để giải quyết vấn đề.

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
│   └── vector_db/                              # ChromaDB (build từ bài 02, dùng lại bài 03, 06)
├── audio/                                      # File audio demo (cho bài 06)
│   ├── 01 SoDienThoai.mp3                      # KH đề cập số điện thoại
│   └── 02 NhuCau.mp3                           # KH nói về nhu cầu tài chính
├── data/
│   ├── san-pham/, lai-suat/, quy-dinh/, quy-trinh/, faq/, nhan-vien/, khach-hang/
│   └── tin-dung/                               # Hồ sơ thẩm định tín dụng (cho bài 04)
│       ├── thuc_pham_xanh_viet.md              # SME tốt: DSCR 2.11, D/E 0.79, CR 2.25
│       ├── van_tai_tien_phat.md                # SME theo dõi: DSCR 1.20, D/E 0.60, CR 1.12
│       └── xay_dung_phu_hung.md               # SME rủi ro cao: DSCR 0.78, D/E 3.60, CR 0.76
├── data2/                                      # Knowledge base VietBank Ba Đình (80 files)
│   ├── khach_hang/, nhan_vien/, quy_trinh/, san_pham/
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
