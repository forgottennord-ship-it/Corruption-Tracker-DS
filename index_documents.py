# index_documents.py
"""Index all PDF documents for RAG system using Groq + HuggingFace embeddings"""

import os
from pathlib import Path

# Check for API key first
if not os.getenv("GROQ_API_KEY"):
    print("❌ GROQ_API_KEY not set!")
    print("Run: $env:GROQ_API_KEY = 'your-key-here'")
    exit(1)

print("📚 Starting document indexing...")

from llama_index.core import VectorStoreIndex, SimpleDirectoryReader, Settings
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index.llms.groq import Groq

# Configure LLM (Groq - free!)
print("🔧 Configuring Groq LLM...")
Settings.llm = Groq(
    model="llama-3.1-70b-versatile",
    api_key=os.getenv("GROQ_API_KEY")
)

# Configure embeddings (HuggingFace - free, runs locally)
print("🔧 Loading embedding model (first time may take a minute)...")
Settings.embed_model = HuggingFaceEmbedding(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

# Load documents
docs_path = Path("rag/documents/uk_regulations")
print(f"📂 Loading PDFs from: {docs_path}")

documents = SimpleDirectoryReader(
    input_dir=str(docs_path),
    recursive=True,
    required_exts=[".pdf"]
).load_data()

print(f"✅ Loaded {len(documents)} document chunks")

# Create index
print("🔨 Creating vector index (this may take a few minutes for large PDFs)...")
index = VectorStoreIndex.from_documents(
    documents,
    show_progress=True
)

# Save index
persist_dir = Path("rag/data")
persist_dir.mkdir(parents=True, exist_ok=True)

print(f"💾 Saving index to: {persist_dir}")
index.storage_context.persist(persist_dir=str(persist_dir))

print("🎉 Indexing complete!")
print(f"   Documents: {len(documents)} chunks")
print(f"   Index saved to: {persist_dir}")