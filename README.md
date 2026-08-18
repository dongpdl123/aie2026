# AIE2026 — AI Engineering Training

Đây là repo demo của anh **Phạm Đình Lê Đông (dongpdl)** — học viên khóa training **AI Engineering** tại **phòng RMD, Ngân hàng Techcombank**.

Nội dung xoay quanh việc ứng dụng LLM (Claude, OpenAI, Gemini, model local) để xây dựng các giải pháp AI trong lĩnh vực ngân hàng — từ gọi API cơ bản, Embeddings, RAG, cho tới ReAct Agent, Reflection Agent, Multi-Agent và MCP. Dữ liệu sử dụng trong các bài demo (khách hàng, nhân viên, sản phẩm, quy trình...) đều là dữ liệu **giả lập**, phục vụ mục đích đào tạo.

## Cấu trúc theo tuần

| Tuần | Nội dung chính |
| --- | --- |
| [Week01](Week01) | Gọi thử API của các nhà cung cấp AI phổ biến: OpenAI, Anthropic (Claude), Google Gemini, model local qua LM Studio; chatbot có/không có memory |
| [Week02](Week02) | Embeddings & RAG (Retrieval-Augmented Generation) cơ bản cho dữ liệu ngân hàng |
| [Week03](Week03) | Mở rộng RAG + ReAct Agent, Speech-to-Text (Groq Whisper) |
| [Week04](Week04) | Reflection Agent, Multi-Agent phân tán (BĐS, HKD, Supervisor) qua FastAPI |
| [Week05](Week05) | MCP (Model Context Protocol) Agent và các bài thực hành tổng hợp |

## Stack kỹ thuật

| Thành phần | Thư viện |
| --- | --- |
| LLM | `anthropic` (Claude), `openai`, `google-generativeai`, `ollama` |
| Embedding / Vector store | `langchain-huggingface`, `chromadb`, `langchain-chroma` |
| Orchestration | `langchain`, `langgraph` |
| UI demo | `gradio` |
| Notebooks | `jupyterlab` |
| Môi trường | Python 3.13, `.venv` |

## Lưu ý

- Mỗi thư mục tuần có `README.md`/`Makefile` riêng với hướng dẫn cài đặt và chạy chi tiết.
- Không commit API key hoặc file `.env` lên git.
- Dữ liệu ngân hàng (khách hàng, nhân viên, sản phẩm, quy trình...) là dữ liệu hư cấu, không dùng cho mục đích thương mại hay tư vấn tài chính thực tế.
