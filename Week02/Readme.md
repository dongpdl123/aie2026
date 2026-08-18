# LW02 — Demo Embeddings & RAG cho Nhân viên Ngân hàng

## Mục tiêu

Project này là tài liệu học tập và demo thực hành, giúp nhân viên ngân hàng hiểu và ứng dụng hai khái niệm cốt lõi của AI hiện đại:

1. **Embeddings** — cách biến văn bản (quy định, hợp đồng, FAQ nội bộ) thành vector số để máy tính hiểu được ngữ nghĩa.
2. **RAG (Retrieval-Augmented Generation)** — cách kết hợp cơ sở dữ liệu nội bộ với LLM để trả lời câu hỏi chính xác, có trích dẫn nguồn, không hallucinate.

Đối tượng học viên: nhân viên ngân hàng không có nền tảng kỹ thuật sâu — ưu tiên giải thích bằng ví dụ thực tế từ lĩnh vực tài chính/ngân hàng.

## Stack kỹ thuật

| Thành phần       | Thư viện                                                        |
| ---------------- | --------------------------------------------------------------- |
| Embedding models | `langchain-huggingface`                                         |
| Vector store     | `chromadb`, `langchain-chroma`                                  |
| LLM              | `anthropic` (Claude), `openai`, `google-generativeai`, `ollama` |
| Orchestration    | `langchain`                                                     |
| UI demo          | `gradio`                                                        |
| Notebooks        | `jupyterlab`                                                    |
| Môi trường       | Python 3.13, `.venv`                                            |

## Cấu trúc dự kiến

```
LW02/
├── notebooks/        # Jupyter notebooks từng bài học
├── data/             # Dữ liệu mẫu (văn bản ngân hàng, FAQ, quy định)
├── requirements.txt
└── Makefile
```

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
- Ưu tiên model chạy local (sentence-transformers, ollama) để demo offline trong phòng họp.

## Biến môi trường

Xem file `.env` (không commit). Cần có:

```
ANTHROPIC_API_KEY=...
OPENAI_API_KEY=...
GOOGLE_API_KEY=...
```
