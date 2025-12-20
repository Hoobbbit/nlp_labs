from tools.anki_deck import create_apkg
from state import PrepState
from langgraph.graph import StateGraph, END
from agents.generator import generator_node
from agents.reviewer import reviewer_node
from agents.topic_analyzer import topic_analyzer_node
from langgraph.checkpoint.memory import MemorySaver

def anki_packer_node(state: PrepState):
    print("Сборка колоды...")
    saved_path = create_apkg(state['generated_cards'], topic_name=state['query'])
    return {"final_filepath": saved_path}

def create_graph():
    workflow = StateGraph(PrepState)

    workflow.add_node("analyzer", topic_analyzer_node)
    workflow.add_node("generator", generator_node)
    workflow.add_node("reviewer", reviewer_node)
    workflow.add_node("packer", anki_packer_node)

    workflow.set_entry_point("analyzer")
    workflow.add_edge("analyzer", "generator")
    workflow.add_edge("generator", "reviewer")

    def check_review(state: PrepState):
        status = str(state.get('review_status')).lower().strip()
        retry = state.get('retry_count', 0)

        print(f"Логирование: Проверка вызова ревьюера. Status='{status}', Retry={retry}")
        
        if status in ['approve', 'approved'] or retry >= 3:
            print("Логирование: Решение -> Сборщик")
            return "go_to_packer"
        
        if status == 'human_rejected':
            print("Логирование: Решение -> Генерация")
            return "go_to_generator"
        
        print("Логирование: Решение -> Генерация")
        return "go_to_generator"

    workflow.add_conditional_edges(
        "reviewer",
        check_review,
        {"go_to_packer": "packer", 
        "go_to_generator": "generator"}
    )
    workflow.add_edge("packer", END)

    memory = MemorySaver()

    return workflow.compile(
        checkpointer=memory, 
        interrupt_before=["packer"] 
    )