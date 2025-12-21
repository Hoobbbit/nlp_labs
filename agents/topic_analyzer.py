import os
from langchain_core.prompts import ChatPromptTemplate
from langgraph.prebuilt import create_react_agent
from state import PrepState, ReviewResult  
from config import llm     
from tools.tools_search import all_tools

def load_analyzer_prompt() -> str:
    prompt_path = os.path.join("prompts", "topic_analyzer_prompt.md")
    with open(prompt_path, 'r', encoding='utf-8') as f:
        return f.read()

def topic_analyzer_node(state: PrepState):
    query = state['query']
    
    system_text = load_analyzer_prompt()
    agent = create_react_agent(llm, all_tools, prompt=system_text)
    
    result = agent.invoke({"messages": [("user", query)]})
    final_context = result["messages"][-1].content
    
    if len(final_context) < 500:
        print(f"[Analyzer]Слишком короткий контекст ({len(final_context)} символов). глубокий поиск...")
        
        deeper_prompt = f"{query}\nПожалуйста, выполни более глубокий поиск. Если информации мало, попробуй синонимы и связанные термины."
        result2 = agent.invoke({"messages": [("user", deeper_prompt)]})
        final_context += "\n[Дополнительный поиск]:\n" + result2["messages"][-1].content
        
        print(f"[Analyzer] После уточнения и глубокого поиска: {len(final_context)} символов")
    
    print(f"Общий контекст ({len(final_context)} символов).")
    return {"documents_context": final_context}
