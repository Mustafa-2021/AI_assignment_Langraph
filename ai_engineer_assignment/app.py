import streamlit as st
from pipeline import AIPipeline
from pdf_processor import PDFProcessor
import os
import tempfile

st.set_page_config(
    page_title="AI Pipeline Chat",
    layout="wide"
)

if "messages" not in st.session_state:
    st.session_state.messages = []

if "pipeline" not in st.session_state:
    st.session_state.pipeline = AIPipeline()

if "pdf_loaded" not in st.session_state:
    st.session_state.pdf_loaded = False

st.title("AI Pipeline Chat Assistant")
st.markdown("Ask questions about weather or uploaded PDF documents!")
with st.sidebar:
    st.header("📄 Document Management")
    
    uploaded_file = st.file_uploader("Upload a PDF", type=["pdf"])
    
    if uploaded_file is not None:
        if st.button("Process PDF"):
            with st.spinner("Processing PDF..."):
                with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
                    tmp_file.write(uploaded_file.getvalue())
                    pdf_path = tmp_file.name

                try:
                    processor = PDFProcessor()
                    chunks = processor.process_pdf(pdf_path)

                    st.session_state.pipeline.vector_store.clear_collection()
                    st.session_state.pipeline.vector_store.add_documents(chunks)

                    st.session_state.pdf_loaded = True
                    st.success(f"✅ Processed {len(chunks)} chunks from PDF")

                finally:
                    if os.path.exists(pdf_path):
                        os.remove(pdf_path)
    
    if st.session_state.pdf_loaded:
        st.info("✅ PDF loaded and ready for queries")
    
    st.markdown("---")
    st.markdown("### 💡 Example Queries")
    st.markdown("**Weather:**")
    st.code("What's the weather in London?")
    st.code("Temperature in New York")
    
    st.markdown("**Documents:**")
    st.code("Summarize the main points")
    st.code("What does the document say about...?")
    
    if st.button("Clear Chat History"):
        st.session_state.messages = []
        st.rerun()

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("Ask a question..."):
    st.session_state.messages.append({"role": "user", "content": prompt})

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            result = st.session_state.pipeline.process_query(prompt)

            response = result.get("llm_response", "Sorry, I couldn't process your request.")

            st.markdown(response)

            with st.expander("📊 Query Details"):
                st.write(f"**Query Type:** {result.get('query_type', 'Unknown')}")
                
                if result.get("query_type") == "weather":
                    weather_data = result.get("weather_data", {})
                    if weather_data.get("status") == "success":
                        st.json(weather_data)
                
                elif result.get("query_type") == "document":
                    docs = result.get("retrieved_documents", [])
                    if docs:
                        st.write(f"**Retrieved {len(docs)} relevant chunks**")
                        for i, doc in enumerate(docs):
                            st.write(f"Chunk {i+1} (Score: {doc['score']:.3f})")
                            st.text(doc['text'][:200] + "...")

    st.session_state.messages.append({"role": "assistant", "content": response})