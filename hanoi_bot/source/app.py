import streamlit as st
import config
from rag_engine import RAGEngine

# ==========================================
# 1. CẤU HÌNH TRANG
# ==========================================
st.set_page_config(page_title="Hanoi Travel Bot", page_icon="🐢", layout="wide")

# ==========================================
# 2. CSS GIAO DIỆN
# ==========================================
st.markdown("""
<style>
    /* Header chính */
    .main-header {
        font-family: 'Segoe UI', sans-serif;
        font-size: 2.5rem; 
        font-weight: bold; 
        color: #b93325; 
        text-align: center; 
        margin-bottom: 20px;
    }
    
    /* Bong bóng chat */
    [data-testid="stChatMessage"]:nth-child(odd) {
        background-color: #E3F2FD; 
        border: 1px solid #BBDEFB;
        border-radius: 15px 15px 0px 15px;
        padding: 15px;
    }
    [data-testid="stChatMessage"]:nth-child(even) {
        background-color: #F8F9FA;
        border: 1px solid #E9ECEF;
        border-radius: 15px 15px 15px 0px;
        padding: 15px;
    }
    
    /* Input field */
    .stTextInput input {
        border-radius: 25px;
        border: 1px solid #DDD;
    }

    /* Tùy chỉnh nút bấm trong Sidebar */
    .stButton button {
        width: 100%;
        border-radius: 8px;
        border: 1px solid #EEEEEE;
        text-align: left; 
        padding: 5px 10px;
        font-size: 0.9rem;
    }
    .stButton button:hover {
        border-color: #4A90E2;
        color: #4A90E2;
        background-color: #F0F8FF;
    }
    
    /* Riêng nút Xóa Lịch sử thì căn giữa */
    div[data-testid="stVerticalBlock"] > div:nth-child(5) .stButton button {
         text-align: center;
         background-color: #FFEBEE;
         border-color: #FFCDD2;
         color: #D32F2F;
    }
</style>
""", unsafe_allow_html=True)

# --- KHỞI TẠO STATE ---
if "messages" not in st.session_state:
    st.session_state.messages = []

if "sidebar_prompt" not in st.session_state:
    st.session_state.sidebar_prompt = None

# --- LOAD ENGINE ---
@st.cache_resource
def load_engine():
    try:
        return RAGEngine()
    except Exception as e:
        return str(e)

engine = load_engine()

if isinstance(engine, str):
    st.error(f"⚠️ Lỗi khởi động Engine: {engine}")
    st.stop()

# ==========================================
# 3. HÀM XỬ LÝ TRẢ LỜI
# ==========================================
def handle_response(user_input):
    # 1. Hiển thị câu hỏi User
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user", avatar="👤"):
        st.markdown(user_input)

    # 2. Xử lý Bot trả lời
    with st.chat_message("assistant", avatar="🐢"):
        with st.spinner("Đang tra cứu dữ liệu..."):
            answer, sources = engine.generate_response(user_input, st.session_state.messages)
            
            st.markdown(answer)
            
            if sources:
                with st.expander("📚 Nguồn dữ liệu tham khảo"):
                    for i, doc in enumerate(sources):
                        st.markdown(f"**Nguồn {i+1}:**")
                        st.caption(doc.page_content[:300] + "...")
    
    # 3. Lưu câu trả lời Bot
    st.session_state.messages.append({"role": "assistant", "content": answer})

# ==========================================
# 🟢 SIDEBAR (MENU & LỊCH SỬ)
# ==========================================
with st.sidebar:
    st.image("https://th.bing.com/th/id/R.6fe3a3d397f6ac7a6054c9c0417ea606?rik=vJRW8OheYTpE%2bw&pid=ImgRaw&r=0", width=160)
    st.title("🧳 Menu")
    
    # --- A. GỢI Ý NHANH (ĐÃ THÊM MỚI) ---
    st.markdown("**💡 Gợi ý nhanh**")
    
    if st.button("🍜 Phở ngon Hà Nội", use_container_width=True):
        st.session_state.sidebar_prompt = "Phở ngon ở Hà Nội có quán nào nổi tiếng?"
    
    # --- MỚI 1: Bún chả ---
    if st.button("🍖 Bún chả Obama", use_container_width=True):
        st.session_state.sidebar_prompt = "Quán bún chả Hương Liên (Obama) ở đâu và giá cả thế nào?"

    if st.button("☕ Cafe trứng Giảng", use_container_width=True):
        st.session_state.sidebar_prompt = "Quán Cafe Giảng ở đâu và có gì đặc biệt?"
    
    # --- MỚI 2: Văn Miếu ---
    if st.button("🏛️ Văn Miếu Quốc Tử Giám", use_container_width=True):
        st.session_state.sidebar_prompt = "Giới thiệu về Văn Miếu Quốc Tử Giám và giá vé tham quan."
        
    if st.button("📸 Điểm check-in đẹp", use_container_width=True):
        st.session_state.sidebar_prompt = "Những địa điểm chụp ảnh đẹp và hot ở Hà Nội?"

    st.divider()

    # --- B. LỊCH SỬ CÂU HỎI ---
    st.markdown("**🕒 Lịch sử câu hỏi** ")
    
    user_questions = [msg['content'] for msg in st.session_state.messages if msg['role'] == 'user']
    
    if user_questions:
        for i, q in enumerate(reversed(user_questions)):
            display_text = q[:28] + "..." if len(q) > 28 else q
            if st.button(f"▫️ {display_text}", key=f"history_{i}", help=q, use_container_width=True):
                st.session_state.sidebar_prompt = q
                st.rerun()
    else:
        st.caption("Chưa có lịch sử.")

    st.divider()
    # Nút Xóa Lịch Sử
    if st.button("🗑️ Xóa tất cả", type="primary", use_container_width=True):
        st.session_state.messages = []
        st.session_state.sidebar_prompt = None
        st.rerun()

# ==========================================
# 🔵 GIAO DIỆN CHÍNH
# ==========================================
st.markdown('<div class="main-header">✈️  Du lịch Hà Nội</div>', unsafe_allow_html=True)

# 1. HIỂN THỊ HỘI THOẠI
for msg in st.session_state.messages:
    icon = "👤" if msg["role"] == "user" else "🐢"
    with st.chat_message(msg["role"], avatar=icon):
        st.markdown(msg["content"])

# 2. XỬ LÝ LOGIC TỪ SIDEBAR
if st.session_state.sidebar_prompt:
    handle_response(st.session_state.sidebar_prompt)
    st.session_state.sidebar_prompt = None
    st.rerun()

# 3. Ô NHẬP LIỆU
if prompt := st.chat_input("Hỏi gì đó về Hà Nội..."):
    handle_response(prompt)
    st.rerun()