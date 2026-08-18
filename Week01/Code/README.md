# Tuần 1 – Gọi thử các AI API

Bài thực hành gọi API từ các nhà cung cấp AI phổ biến: OpenAI, Anthropic (Claude), Google Gemini, và model chạy local qua LM Studio.

---

## Cấu trúc thư mục

```
learn/
├── .env                  # Biến môi trường (API keys) – KHÔNG commit lên git
├── .venv/                # Virtual environment (tự tạo, KHÔNG commit)
├── requirements.txt      # Danh sách thư viện đã dùng
├── Makefile              # Các lệnh tắt để chạy project
├── test_openai.py        # Gọi thử OpenAI API
├── test_anthropic.py     # Gọi thử Anthropic (Claude) API
├── test_gemini.py        # Gọi thử Google Gemini API
├── test_local.py         # Gọi thử model local qua LM Studio
├── 1. noMemory.ipynb     # Notebook: chat không có memory
└── 2. withMemory.ipynb   # Notebook: chat có memory (lưu lịch sử hội thoại)
```

---

## Hướng dẫn cài đặt

### 1. Tạo file `.env`

Tạo file `.env` ở thư mục gốc (copy từ `.env.example` nếu có), điền API key của bạn vào:

```env
OPENAI_API_KEY=sk-...
GEMINI_API_KEY=AIza...
ANTHROPIC_API_KEY=sk-ant-...
```

> **Lưu ý:** File `.env` đã được thêm vào `.gitignore`. Không bao giờ commit API key lên git.

### 2. Cài đặt môi trường

Dùng các lệnh trong `Makefile` để cài đặt nhanh:

```bash
make create_env   # Tạo virtual environment (.venv)
make install      # Cài các thư viện từ requirements.txt
```

### 3. Chạy test

```bash
make test         # Chạy test_openai.py và test_anthropic.py
```

### 4. Mở Jupyter Lab

```bash
make lab          # Mở Jupyter Lab để xem notebook
```

---

## Makefile – Tại sao dùng?

`Makefile` là file chứa các lệnh tắt (shortcut). Thay vì gõ lệnh dài, chỉ cần `make <tên_lệnh>`.

| Lệnh              | Tác dụng                                              |
|-------------------|-------------------------------------------------------|
| `make create_env` | Tạo virtual environment Python 3.13 trong thư mục `.venv` |
| `make install`    | Cài đặt toàn bộ thư viện từ `requirements.txt`        |
| `make freeze`     | Xuất danh sách thư viện hiện tại vào `requirements.txt` |
| `make lab`        | Khởi động Jupyter Lab                                 |
| `make test`       | Chạy các file test để kiểm tra kết nối API            |

---

## `.env` – Biến môi trường

File `.env` lưu các thông tin nhạy cảm (API key, token, password) **tách biệt khỏi code**.

**Tại sao không hardcode key vào code?**
- Tránh vô tình commit key lên GitHub (lộ key = mất tiền, bị khóa tài khoản)
- Dễ thay đổi key mà không sửa code
- Mỗi người trong team dùng key của chính mình

Code đọc biến môi trường thông qua thư viện `python-dotenv`:

```python
from dotenv import load_dotenv
load_dotenv()  # Đọc file .env vào environment
```

---

## `requirements.txt` – Quản lý thư viện

File `requirements.txt` ghi lại **toàn bộ thư viện và version** đang dùng trong project.

**Tại sao cần file này?**

Khi nhiều người cùng làm một project, nếu không đồng bộ version thư viện sẽ xảy ra lỗi kiểu:
- Người A dùng `openai==1.x`, người B dùng `openai==2.x` → code chạy khác nhau
- Thư viện A yêu cầu `pydantic>=1.9`, thư viện B yêu cầu `pydantic<2` → conflict

Với `requirements.txt`, mọi người cài đúng cùng một version:

```bash
# Cài đúng version như requirements.txt
make install
# hoặc
.venv/bin/pip install -r requirements.txt

# Sau khi cài thêm thư viện mới, cập nhật lại file
make freeze
# hoặc
.venv/bin/pip freeze > requirements.txt
```
