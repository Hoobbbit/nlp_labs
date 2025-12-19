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
    print(f"Топик поиска...:")
    
    system_text = load_analyzer_prompt()
    
    agent = create_react_agent(llm, all_tools, prompt=system_text)
    
    result = agent.invoke({"messages": [("user", state['query'])]})
    
    final_context = result["messages"][-1].content
    print(f"Context gathered ({len(final_context)} chars).")
    
    return {"documents_context": final_context}