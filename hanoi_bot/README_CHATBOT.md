
# 🐢 Chatbot Du lịch Hà Nội - HANOI_BOT

**Hanoi Travel Bot** là một trợ lý ảo thông minh sử dụng công nghệ RAG (Retrieval-Augmented Generation) để trả lời các câu hỏi về lịch sử, văn hóa, ẩm thực và địa điểm tham quan tại Hà Nội.

Dự án sử dụng **Google Gemini** làm bộ não xử lý ngôn ngữ và **FAISS** để tìm kiếm thông tin cục bộ cực nhanh và ổn định.

---

## 🚀 Tính năng nổi bật

* 🤖 **AI thông minh:** Sử dụng mô hình `gemini-2.5-flash` (hoặc `gemini-pro`) của Google.
* 📚 **Kiến thức chuyên sâu:** Trả lời dựa trên dữ liệu thực tế (các file text về Hà Nội) thay vì chém gió.
* ⚡ **Tốc độ cao:** Sử dụng FAISS Vector Store giúp tìm kiếm dữ liệu tức thì.
* 🛡 **Ổn định:** Cơ chế xử lý lỗi file, tự động dọn dẹp database cũ, hoạt động tốt trên Windows.
* 🎨 **Giao diện thân thiện:** Tích hợp trên Streamlit dễ sử dụng.

---

## 🛠 Yêu cầu hệ thống

* **Python:** Phiên bản 3.10 trở lên.
* **Hệ điều hành:** Windows, macOS hoặc Linux.
* **API Key:** Cần có Google Gemini API Key (Miễn phí).

---

## 📦 Hướng dẫn Cài đặt (Quan trọng)

Để tránh các lỗi phổ biến trên Windows (như lỗi không tìm thấy file, lỗi font chữ), vui lòng làm đúng theo các bước sau:

### Bước 1: Chuẩn bị thư mục
1.  Tải code về máy.
2.  **ĐỔI TÊN THƯ MỤC** thành không dấu, không khoảng cách.
    * ❌ Sai: `36 Phố Phường`
    * ✅ Đúng: `hanoi_bot`
3.  Nên để thư mục ở đường dẫn ngắn (Ví dụ: `C:\hanoi_bot`).

### Bước 2: Tạo môi trường ảo (Virtual Environment)
Mở **Command Prompt (CMD)** tại thư mục dự án và chạy:

```cmd
# Xóa venv cũ nếu có
rmdir /s /q venv

# Tạo môi trường mới
python -m venv venv

# Kích hoạt môi trường
venv\Scripts\activate

```

*Sau khi kích hoạt, bạn sẽ thấy chữ `(venv)` ở đầu dòng lệnh.*

### Bước 3: Cài đặt thư viện

Chạy lệnh sau để cài đặt các gói cần thiết:

```bash
pip install langchain-community langchain-huggingface langchain-google-genai faiss-cpu streamlit python-dotenv langchain-text-splitters chromadb

```

---

## ⚙️ Cấu hình

1. Tạo một file tên là `.env` trong thư mục `source/`.
2. Mở file `.env` và dán API Key của bạn vào:

```env
GOOGLE_API_KEY=AIzaSyDxxxxxxxxxxxxxxxxxxxxxxxxxxxxx

```

*(Bạn có thể lấy API Key tại: https://aistudio.google.com/app/apikey)*

---

## ▶️ Hướng dẫn sử dụng

### 1. Nạp dữ liệu (Build Database)

Chạy lệnh này để Bot đọc các file `.txt` và tạo bộ nhớ (chỉ cần chạy lần đầu hoặc khi có thêm dữ liệu mới):

```bash
python source/build_database.py

```

*Đợi đến khi báo: `✅ HOÀN TẤT!*`

### 2. Chạy Chatbot

Khởi động ứng dụng giao diện web:

```bash
streamlit run source/app.py

```

Trình duyệt sẽ tự động mở ra địa chỉ `http://localhost:8501`.

---

## 📂 Cấu trúc dự án

```
hanoi_bot/
├── source/
│   ├── .env                   # Chứa API Key (Tự tạo)
│   ├── app.py                 # Giao diện chính (Streamlit)
│   ├── build_database.py      # Script tạo dữ liệu vector (FAISS)
│   ├── config.py              # File cấu hình hệ thống
│   ├── rag_engine.py          # Logic xử lý AI (RAG)
│   ├── spider.py              # (Tùy chọn) Script cào dữ liệu
│   └── hanoi_data_spider/     # Thư mục chứa các file .txt dữ liệu đầu vào
├── venv/                      # Môi trường ảo Python
└── README.md                  # Hướng dẫn sử dụng

```

---

## ❓ Xử lý lỗi thường gặp

**1. Lỗi `Fatal error in launcher...**`

* **Nguyên nhân:** Bạn đã đổi tên thư mục dự án nhưng chưa tạo lại `venv`.
* **Cách sửa:** Xóa thư mục `venv`, sau đó làm lại **Bước 2** ở phần Cài đặt.

**2. Lỗi `ModuleNotFoundError**`

* **Nguyên nhân:** Chưa kích hoạt môi trường ảo hoặc chưa cài thư viện.
* **Cách sửa:** Chạy `venv\Scripts\activate` rồi chạy lại lệnh `pip install ...`.

**3. Lỗi `404 models/gemini-1.5-flash is not found**`

* **Nguyên nhân:** Model chưa được hỗ trợ hoặc sai tên.
* **Cách sửa:** Mở file `source/config.py`, đổi `LLM_MODEL` thành `"gemini-pro"`.

**4. Lỗi `Error loading hnsw index` (Nếu dùng Chroma cũ)**

* **Cách sửa:** Chúng tôi đã chuyển sang dùng **FAISS** trong phiên bản này để khắc phục triệt để lỗi trên. Hãy chắc chắn bạn đang dùng code mới nhất.

---

## 👨‍💻 Tác giả

Dự án được phát triển để hỗ trợ du lịch Hà Nội.

```

```