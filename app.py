import io
import streamlit as st
import anthropic
from pypdf import PdfReader

client = anthropic.Anthropic(api_key=st.secrets["ANTHROPIC_API_KEY"])

STOP = {"what", "which", "that", "this", "exact", "number", "file", "were",
        "from", "does", "your", "with", "have", "tell", "about", "many", "much"}

@st.cache_data
def load_pages(file_bytes):
    reader = PdfReader(io.BytesIO(file_bytes))
    return [p.extract_text() or "" for p in reader.pages]

def rank_pages(question, pages, n=3):
    words = [w.lower().strip("?.,") for w in question.split()]
    words = [w for w in words if len(w) > 3 and w not in STOP]
    scored = []
    for i, text in enumerate(pages):
        low = text.lower()
        scored.append((sum(low.count(w) for w in words), i))
    scored.sort(reverse=True)
    return [i for score, i in scored[:n]]

def ask(question, pages):
    idx = rank_pages(question, pages)
    excerpts = "\n\n".join(f"[Page {i + 1}]\n{pages[i]}" for i in idx)
    prompt = f"""Answer the question using ONLY the excerpts below.
Rules:
- Use ONLY the excerpts. Never use your own knowledge.
- Cite the page for every fact, like (page 1).
- If the answer is not in the excerpts, reply exactly: "Not found in the excerpts."

EXCERPTS:
{excerpts}

QUESTION: {question}"""
    response = client.messages.create(
        model="claude-haiku-5-5",
        max_tokens=1500,
        messages=[{"role": "user", "content": prompt}],
    )
    for block in response.content:
        if block.type == "text":
            return block.text
    return "No text answer returned."

st.title("Document Q&A with citations")

uploaded = st.file_uploader("Upload a PDF", type="pdf")

if uploaded:
    pages = load_pages(uploaded.getvalue())
    st.success(f"Loaded {len(pages)} pages")
    question = st.text_input("Ask a question about the document")
    if question:
        with st.spinner("Searching..."):
            st.write(ask(question, pages))
else:
    st.info("Upload a PDF to start.")
