import os
import streamlit as st
from dotenv import load_dotenv

# Existing utilities
from utils.transcript import extract_youtube_transcript, parse_uploaded_txt
from utils.llm import generate_exam_kit

# LangChain & RAG utilities
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings, ChatGoogleGenerativeAI

load_dotenv()

# 1. Page Configuration & Custom CSS
st.set_page_config(
    page_title="Lecture Video to Exam Prep Kit Generator",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .main-title {
        font-size: 2.5rem;
        font-weight: 700;
        color: #1E3A8A;
        margin-bottom: 0.2rem;
    }
    .sub-title {
        font-size: 1.1rem;
        color: #4B5563;
        margin-bottom: 2rem;
    }
    .stButton>button {
        width: 100%;
        border-radius: 8px;
        height: 3em;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)


# 2. RAG Helper Function: Build Vector Database
def build_vector_store(text: str):
    """
    Splits text into chunks and indexes them into ChromaDB with Gemini Embeddings.
    """
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        st.error("Missing GEMINI_API_KEY environment variable.")
        return None

    # 1. Chunking
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)
    chunks = text_splitter.split_text(text)

    # 2. Embeddings
    embeddings = GoogleGenerativeAIEmbeddings(
        model="gemini-embedding-2-preview",
        google_api_key=api_key
    )

    # 3. Create Chroma In-Memory Vector Store
    vector_db = Chroma.from_texts(
        texts=chunks,
        embedding=embeddings,
        collection_name="lecture_transcript"
    )
    return vector_db


# 3. Sidebar Setup
with st.sidebar:
    st.markdown("## 🧠 Technical Highlights")
    st.markdown("---")
    
    st.markdown("### 🎯 Prompt Engineering")
    st.markdown("""
    - **Structured Output Generation:** Designed system prompts to force clean, parseable Markdown notes.
    - **Persona Grounding:** Programmed Gemini as a academic tutor for exam-ready summaries.
    """)
    
    st.markdown("---")
    
    st.markdown("### 🔍 RAG Architecture")
    st.markdown("""
    - **Chunking Strategy:** `RecursiveCharacterTextSplitter` (1000 tokens, 150 overlap) to preserve context.
    - **Vector Store:** In-memory **ChromaDB** with Google Gemini embeddings (`embedding-001`).
    - **Grounded Q&A:** Similarity retrieval ($k=3$) to prevent hallucinations in lecture Q&A.
    """)
    
    st.markdown("---")
    
    st.markdown("### 🚀 Web Deployment")
    st.markdown("""
    - **Streamlit Framework:** Stateful frontend UI managing vector DB session state.
    - **Data Pipeline:** Real-time YouTube subtitle parsing & text file stream decoding.
    """)

# 4. Main Header & Dual-Source Input Section
st.markdown('<div class="main-title">AI Exam Prep Kit</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">Transform YouTube lectures or recorded session transcripts into complete study kits and ask questions via RAG.</div>', unsafe_allow_html=True)

# Tabs for YouTube URL and Local College Video Transcript
tab1, tab2 = st.tabs(["Source 1: YouTube Video", "Source 2: College Video Transcript"])

transcript_text = ""

with tab1:
    youtube_url = st.text_input("Enter YouTube Video Link:", placeholder="https://www.youtube.com/watch?v=...")
    if youtube_url:
        with st.spinner("Extracting YouTube Transcript..."):
            text, err = extract_youtube_transcript(youtube_url)
            if err:
                st.error(f"❌ {err}")
            else:
                transcript_text = text
                st.success(f"✅ YouTube Transcript Extracted ({len(transcript_text.split())} words)")

with tab2:
    uploaded_file = st.file_uploader(
        "Upload `.txt` transcript file:", 
        type=["txt"]
    )
    
    pasted_text = st.text_area(
        "OR Paste transcript text directly:",
        placeholder="Paste transcript text here...",
        height=180
    )
    
    if uploaded_file is not None:
        text, err = parse_uploaded_txt(uploaded_file)
        if err:
            st.error(f"❌ {err}")
        else:
            transcript_text = text
            st.success(f"✅ File Transcript Loaded ({len(transcript_text.split())} words)")
            
    elif pasted_text.strip():
        transcript_text = pasted_text.strip()
        st.success(f"✅ Pasted Text Loaded ({len(transcript_text.split())} words)")


# 5. Transcript Preview & Generation Action
if transcript_text:
    st.markdown("---")
    st.subheader("Transcript Preview")
    with st.expander("Click to expand raw transcript preview", expanded=False):
        st.text_area("Raw Text Preview", transcript_text[:1500] + "...", height=150, disabled=True)

    st.markdown("### Generate Study Kit")
    
    if st.button("Generate Complete Exam Prep Kit", type="primary"):
        
        with st.status(" Processing pipeline...", expanded=True) as status:
            # Step A: Notes Generation
            st.write("1️⃣ Generating Structured Notes & Viva Questions with Gemini LLM...")
            exam_kit_markdown = generate_exam_kit(transcript_text)
            st.session_state['exam_kit'] = exam_kit_markdown

            # Step B: Index Vector Store for RAG
            st.write("2️⃣ Chunking transcript & indexing into ChromaDB Vector Store...")
            vector_db = build_vector_store(transcript_text)
            st.session_state['vector_db'] = vector_db

            # Clear old chat history when a new transcript is generated
            st.session_state['chat_messages'] = []

            status.update(label="Exam Prep Kit & RAG Database Ready!", state="complete")


# 6. Display Dashboard Output & Interactive RAG Chatbot
if 'exam_kit' in st.session_state:
    st.markdown("---")
    
    # Render Generated Study Kit Notes
    st.markdown(st.session_state['exam_kit'])
    
    # Download Notes Button
    st.download_button(
        label="📄 Download Full Study Kit (.md)",
        data=st.session_state['exam_kit'],
        file_name="Exam_Prep_Kit_Notes.md",
        mime="text/markdown"
    )

    st.markdown("---")
    
    # 7. Interactive RAG Chat Section
    st.header("💬 Ask Questions About the Lecture (RAG Bot)")
    st.caption("Ask specific questions, definitions, or clarifications. Answers are grounded in your transcript context.")

    # Initialize chat history in session state
    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = []

    # Display past conversation messages
    for msg in st.session_state.chat_messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # Chat Input Box
    if user_query := st.chat_input("e.g., What was discussed regarding the main formula?"):
        # Display user message
        st.session_state.chat_messages.append({"role": "user", "content": user_query})
        with st.chat_message("user"):
            st.markdown(user_query)

        # Generate RAG response
        with st.chat_message("assistant"):
            with st.spinner("Retrieving relevant context from vector database..."):
                vector_db = st.session_state.get("vector_db")
                
                if vector_db:
                    # Retrieve top 3 relevant text chunks
                    retriever = vector_db.as_retriever(search_kwargs={"k": 3})
                    docs = retriever.invoke(user_query)
                    context_text = "\n\n".join([doc.page_content for doc in docs])
                    
                    # Call Gemini with retrieved context
                    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
                    llm = ChatGoogleGenerativeAI(
                        model="gemini-2.5-flash",
                        google_api_key=api_key,
                        temperature=0.3
                    )
                    
                    prompt = f"""You are an expert AI tutor. Answer the student's question based strictly on the provided lecture transcript context.
If the answer cannot be deduced from the context, clearly state that the transcript does not contain enough details on that specific topic.

Lecture Transcript Context:
{context_text}

Student Question: {user_query}
Answer:"""

                    response = llm.invoke(prompt)
                    bot_answer = response.content
                else:
                    bot_answer = "⚠️ Vector database is not loaded. Please generate the exam prep kit first."

                st.markdown(bot_answer)
                st.session_state.chat_messages.append({"role": "assistant", "content": bot_answer})
