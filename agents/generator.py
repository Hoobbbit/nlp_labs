import os
from langchain_core.prompts import ChatPromptTemplate
from state import PrepState, CardSet 
from config import llm     

def load_generator_prompt() -> str:
    prompt_path = os.path.join("prompts", "generator_prompt.md")
    with open(prompt_path, 'r', encoding='utf-8') as f:
        return f.read()

def generator_node(state: PrepState):
    print("Шенерируем карты в колоду...")
    context = state['documents_context']
    feedback = state.get('feedback', "")

    feedback_msg = ""
    if feedback:
        print(f"Исправляем карты на основе фидбека: {feedback}")
        feedback_msg = f"ПРЕДЫДУЩИЙ ФИДБЕК (ОБЯЗАТЕЛЬНО ИСПРАВИТЬ!): {feedback}"
    
    system_text = load_generator_prompt()

    prompt = ChatPromptTemplate.from_messages([
        ("system", system_text),
        ("human", "Контекст: {context}\nФидбек: {feedback_msg}") 
    ])
    
    structured_llm = llm.with_structured_output(CardSet)
    res = structured_llm.invoke(prompt.format(context=context, feedback_msg=feedback_msg))
    
    cards_dicts = [c.model_dump() for c in res.cards]
    
    return {
        "generated_cards": cards_dicts,
        "retry_count": state.get("retry_count", 0) + 1
    }