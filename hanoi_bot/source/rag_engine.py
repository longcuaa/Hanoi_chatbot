import os
import config
# THAY ĐỔI: Import FAISS
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate

class RAGEngine:
    def __init__(self):
        self.embedding_model = HuggingFaceEmbeddings(model_name=config.EMBEDDING_MODEL)

        # Kiểm tra folder
        if not os.path.exists(config.DB_PATH):
            raise FileNotFoundError("Chưa có dữ liệu. Hãy chạy 'python source/build_database.py'!")

        print(f"Đang tải FAISS index từ {config.DB_PATH}...")
        try:
            # Load FAISS từ ổ cứng
            self.vectorstore = FAISS.load_local(
                config.DB_PATH, 
                self.embedding_model,
                allow_dangerous_deserialization=True # Bắt buộc để load file local an toàn
            )
        except Exception as e:
            raise RuntimeError(f"Lỗi tải FAISS: {e}")

        # Cấu hình LLM
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("Thiếu GOOGLE_API_KEY")

        self.llm = ChatGoogleGenerativeAI(
            model=config.LLM_MODEL,
            temperature=config.LLM_TEMP,
            api_key=api_key
        )

        self.prompt = PromptTemplate.from_template("""
        Bạn là hướng dẫn viên du lịch Hà Nội. Dựa vào thông tin sau để trả lời:
        
        Ngữ cảnh:
        {context}
        
        Lịch sử chat:
        {chat_history}
        
        Câu hỏi: {question}
        """)

    def generate_response(self, question, chat_history_list):
        # Tìm kiếm
        try:
            docs = self.vectorstore.similarity_search(question, k=config.VECTOR_K)
        except Exception as e:
            return f"Lỗi tìm kiếm: {e}", []

        # Tạo context
        context_text = "\n\n".join([d.page_content for d in docs])
        
        # Tạo history
        history_text = ""
        for msg in chat_history_list:
            role = "User" if msg['role'] == 'user' else "Bot"
            history_text += f"{role}: {msg['content']}\n"

        # Gọi AI
        chain = self.prompt | self.llm
        try:
            res = chain.invoke({
                "context": context_text,
                "chat_history": history_text,
                "question": question
            })
            return res.content, docs
        except Exception as e:
            return f"Lỗi AI: {e}", []