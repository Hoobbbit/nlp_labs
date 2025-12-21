import os
import json
from langchain_core.tools import tool
from qdrant_client import QdrantClient
from langchain_huggingface import HuggingFaceEmbeddings
from dotenv import load_dotenv
from config import qdrant_client, embeddings_model, col_name

load_dotenv()

@tool
def get_lecture_list():
    """
    Возвращает список доступных лекций.
    Используй это первым шагом, чтобы понять, какие темы есть в базе.
    """
    print("[Tool] get_lecture_list called")
    index_path = "lectures_index.json"
    if not os.path.exists(index_path):
        return "Index file not found. Database might be empty."
    try:
        with open(index_path, "r", encoding="utf-8") as f:
            lectures = json.load(f)
        
        if not lectures:
            return "Список лекций пуст."
            
        return "Available Lectures:\n" + "\n".join([f"- {l}" for l in sorted(lectures)])
    except Exception as e:
        return f"Error reading index: {e}"


@tool
def search_course_materials(query: str):
    """
    Ищет информацию внутри лекций по запросу.
    Возвращает релевантные фрагменты текста из базы знаний.
    """
    print(f"[Tool] Searching Qdrant for: '{query}'")
    
    try:
        vector = embeddings_model.embed_query(f"query: {query}")
        
        hits = qdrant_client.query_points(
            collection_name=col_name,
            query=vector,
            limit=10  
        ).points
        
        if not hits:
            print("[Tool] No hits found in Qdrant")
            return "Не найдено подходящего текста в БД."
        
        results = []
        for hit in hits:
            metadata = hit.payload.get('metadata', {})
            source = metadata.get('source', 'Unknown')
            page = metadata.get('page', '?')
            text = hit.payload.get('page_content', '')

            snippet = f"Source: {source} (Page {page})\nText: {text[:500]}..."
            results.append(snippet)
            
        return "\n\n".join(results)
        
    except Exception as e:
        return f"Ошибка при поиске в БД: {str(e)}"

all_tools = [get_lecture_list, search_course_materials]
