import os
import json
import fitz 
from pptx import Presentation
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import Qdrant
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams
from dotenv import load_dotenv

load_dotenv()

QDRANT_URL = "http://localhost:6333"
COLLECTION_NAME = "course_materials"
DATA_FOLDER = "./lectures"   
MODEL_NAME = "intfloat/e5-small"    

client = QdrantClient(url=QDRANT_URL)
print(f"Loading model {MODEL_NAME}...")
embeddings = HuggingFaceEmbeddings(model_name=MODEL_NAME)

def extract_text_from_pdf(filepath):
    """Извлекает текст из PDF"""
    doc = fitz.open(filepath)
    text_data = []
    for i, page in enumerate(doc):
        text = page.get_text()
        if text.strip():
            text_data.append({
                "text": text,
                "metadata": {"source": os.path.basename(filepath), "page": i + 1, "type": "pdf"}
            })
    return text_data

def extract_text_from_pptx(filepath):
    """Извлекает текст из PPTX слайд за слайдом"""
    prs = Presentation(filepath)
    text_data = []
    for i, slide in enumerate(prs.slides):
        slide_text = []
        for shape in slide.shapes:
            if hasattr(shape, "text"):
                slide_text.append(shape.text)
        
        full_text = "\n".join(slide_text)
        if full_text.strip():
            text_data.append({
                "text": full_text,
                "metadata": {"source": os.path.basename(filepath), "page": i + 1, "type": "slide"}
            })
    return text_data

def process_documents():
    if not client.collection_exists(COLLECTION_NAME):
        print(f"Creating collection {COLLECTION_NAME}...")
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(size=384, distance=Distance.COSINE), 
        )

    all_docs = []
    unique_lectures = set()
    
    print(f"Scanning folder: {DATA_FOLDER}")
    if not os.path.exists(DATA_FOLDER):
        os.makedirs(DATA_FOLDER)
        print(f"Folder created at {DATA_FOLDER}. Put your files there and run again.")
        return
    
    files = os.listdir(DATA_FOLDER)
    if not files:
        print("Folder is empty!")
        return
        
    for filename in files:
        filepath = os.path.join(DATA_FOLDER, filename)
        
        raw_pages = []
        try:
            if filename.lower().endswith(".pdf"):
                print(f"Processing PDF: {filename}")
                raw_pages = extract_text_from_pdf(filepath)
            elif filename.lower().endswith(".pptx"):
                print(f"Processing PPTX: {filename}")
                raw_pages = extract_text_from_pptx(filepath)
            else:
                print(f"Skipping unknown file: {filename}")
                continue
        except Exception as e:
            print(f"Error processing {filename}: {e}")
            continue

        clean_name = os.path.splitext(filename)[0]
        unique_lectures.add(clean_name)

        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=100,
            separators=["\n\n", "\n", ". ", " ", ""]
        )

        for page in raw_pages:
            chunks = text_splitter.split_text(page["text"])
            for chunk in chunks:
                all_docs.append(
                    {
                        "page_content": chunk,
                        "metadata": page["metadata"]
                    }
                )

    if not all_docs:
        print("No documents found!")
        return

    print(f"Total chunks created: {len(all_docs)}")
    print("Embedding and uploading to Qdrant...")

    
    langchain_docs = [
        Document(page_content=d["page_content"], metadata=d["metadata"]) 
        for d in all_docs
    ]

    Qdrant.from_documents(
        langchain_docs,
        embeddings,
        url=QDRANT_URL,
        collection_name=COLLECTION_NAME,
        force_recreate=False
    )
    
    print("All documents indexed.")
    index_path = "./artifacts/lectures_index.json"
    with open(index_path, "w", encoding="utf-8") as f:
        json.dump(list(unique_lectures), f, ensure_ascii=False, indent=2)
        
    print(f"lecture list in {index_path}")