#ChromaDB search, knowledge base
import os
from pathlib import Path
import chromadb
from sentence_transformers import SentenceTransformer
from pypdf import PdfReader

# Initialize ChromaDB client and embedding model
client = chromadb.Client()
embedding_model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')


def chunk_text(text, chunk_size=400, overlap=50):
    """Splits documents into overlapping chunks of 400 characters."""
    chunks = []
    stride = chunk_size - overlap
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunk = text[start:end]
        chunks.append(chunk)
        if end == len(text):
            break
        start += stride
    return chunks


def build_knowledge_base(force_rebuild=False):
    """Reads all files in data/, chunks them, embeds with sentence-transformers, stores in ChromaDB. Run once."""
    data_dir = Path("data")
    if not data_dir.exists():
        print("data/ directory not found")
        return
    
    # Create or get collection
    collection = client.get_or_create_collection(name="knowledge_base")
    
    # Check if knowledge base already exists
    if not force_rebuild:
        existing_count = collection.count()
        if existing_count > 0:
            print(f"Knowledge base already exists with {existing_count} chunks. Skipping rebuild. Pass force_rebuild=True to rebuild.")
            return
    
    chunk_id = 0
    for file_path in data_dir.rglob("*"):
        if file_path.is_file():
            try:
                text = ""
                # Handle PDF files
                if file_path.suffix.lower() == ".pdf":
                    reader = PdfReader(file_path)
                    for page in reader.pages:
                        text += page.extract_text()
                else:
                    # Handle text files
                    with open(file_path, 'r', encoding='utf-8') as f:
                        text = f.read()
                
                # Chunk text
                chunks = chunk_text(text)
                
                # Process each chunk
                for chunk in chunks:
                    if chunk.strip():  # Only process non-empty chunks
                        # Embed with multilingual model
                        embedding = embedding_model.encode(chunk)
                        
                        # Store in ChromaDB
                        collection.add(
                            ids=[f"chunk_{chunk_id}"],
                            embeddings=[embedding.tolist()],
                            documents=[chunk],
                            metadatas=[{"source": str(file_path)}]
                        )
                        chunk_id += 1
            except Exception as e:
                print(f"Error processing {file_path}: {e}")
    
    print(f"Knowledge base built with {chunk_id} chunks")


def search(query):
    """Embeds the user's message, finds top 3 similar chunks, returns them as a string."""
    collection = client.get_or_create_collection(name="knowledge_base")
    
    # Embed the query with multilingual model
    query_embedding = embedding_model.encode(query)
    
    # Search in ChromaDB for top 3 results
    results = collection.query(
        query_embeddings=[query_embedding.tolist()],
        n_results=3
    )
    
    # Format results as string
    if results['documents'] and results['documents'][0]:
        return "\n---\n".join(results['documents'][0])
    else:
        return "No relevant documents found"    
    