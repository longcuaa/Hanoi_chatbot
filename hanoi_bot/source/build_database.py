import os
import shutil
from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
import config

def build_database():
    print(f"=== TẠO DỮ LIỆU TẠI VỊ TRÍ MỚI: {config.DB_PATH} ===")
    print("(Vị trí này giúp tránh lỗi đường dẫn Tiếng Việt)")

    # 1. Xóa DB cũ để làm sạch
    if os.path.exists(config.DB_PATH):
        try:
            shutil.rmtree(config.DB_PATH)
            print("-> Đã xóa bản cũ.")
        except Exception as e:
            print(f"-> Cảnh báo: Không xóa được bản cũ ({e}), hệ thống sẽ ghi đè.")

    # 2. Đọc dữ liệu
    if not os.path.exists(config.DATA_PATH):
        print(f"❌ Lỗi: Không tìm thấy folder dữ liệu tại {config.DATA_PATH}")
        return

    print("1️ Đang đọc tài liệu...")
    loader = DirectoryLoader(
        config.DATA_PATH, 
        glob="**/*.txt", 
        loader_cls=TextLoader, 
        loader_kwargs={"encoding": "utf-8"}
    )
    docs = loader.load()
    if not docs:
        print("❌ Không có file .txt nào.")
        return
    print(f"-> Đã tải {len(docs)} tài liệu.")

    # 3. Xử lý văn bản
    print("2️⃣ Đang cắt nhỏ văn bản...")
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    splits = splitter.split_documents(docs)

    # 4. Tạo Index
    print("3️⃣ Đang tạo Index (FAISS)...")
    embeddings = HuggingFaceEmbeddings(model_name=config.EMBEDDING_MODEL)
    
    try:
        # Tạo folder chứa DB trước (QUAN TRỌNG)
        if not os.path.exists(config.DB_PATH):
            os.makedirs(config.DB_PATH)

        vectorstore = FAISS.from_documents(splits, embeddings)
        vectorstore.save_local(config.DB_PATH)
        
        print(f"✅ HOÀN TẤT! Database đã lưu an toàn tại: {config.DB_PATH}")
    except Exception as e:
        print(f"❌ LỖI NGHIÊM TRỌNG: {e}")

if __name__ == "__main__":
    build_database()