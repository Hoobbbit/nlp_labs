import os
from langchain_core.prompts import ChatPromptTemplate
from state import PrepState, ReviewResult  
from config import llm     

def load_validation_prompt() -> str:
    prompt_path = os.path.join("prompts", "validation_prompt.md")
    with open(prompt_path, 'r', encoding='utf-8') as f:
        return f.read()

def reviewer_node(state: PrepState):
    print("Проверка созданных карточек...")
    
    system_text = load_validation_prompt()

    prompt = ChatPromptTemplate.from_messages([
        ("system", system_text),
        ("human", "Контекст: {context}\nКарточки: {cards}") 
    ])
    
    structured_llm = llm.with_structured_output(ReviewResult)
    chain = prompt | structured_llm
    
    res = chain.invoke({
        "context": state['documents_context'][:2000],
        "cards": str(state['generated_cards'])
    })
    
    print(f"Verdict: {res.status}")
    return {
        "review_status": res.status, 
        "feedback": res.feedback
    }
