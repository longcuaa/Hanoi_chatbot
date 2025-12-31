import os
from dotenv import load_dotenv

load_dotenv()

# --- CẤU HÌNH ĐƯỜNG DẪN AN TOÀN ---
# Lưu Database ra thư mục gốc của User để tránh lỗi đường dẫn tiếng Việt
USER_HOME = os.path.expanduser("~")
DB_NAME = "hanoi_bot_faiss_db"
DB_PATH = os.path.join(USER_HOME, DB_NAME)

# Đường dẫn dữ liệu (vẫn giữ trong folder source)
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(CURRENT_DIR, "hanoi_data_spider")

# --- MODEL ---
EMBEDDING_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

# SỬA LỖI TẠI ĐÂY:
# Đổi tên model sang bản mới nhất hoặc bản stable
LLM_MODEL = "gemini-2.5-flash" 
# Nếu vẫn lỗi, hãy thử đổi thành "gemini-pro"

LLM_TEMP = 0.3
VECTOR_K = 5