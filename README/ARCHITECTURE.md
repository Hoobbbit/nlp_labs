### Агенты и ответственность
1. Analyzer (Topic Analyzer)
Цель: собрать максимально полный контекст по теме пользователя из базы знаний, используя Qdrant.\
- ​Вход: state["query"].​
- Выход: state["documents_context"].\
Особенность: реализован как ReAct-агент через create_react_agent, который может вызывать инструменты несколько раз, пока не решит, что контекст достаточен.​

2) Generator
Цель: сгенерировать набор карточек (вопрос/ответ/теги) на основе documents_context и (опционально) feedback.\
- Вход:
state["documents_context"]\
state.get("feedback", "")
- Выход:
state["generated_cards"]\
state["retry_count"] += 1\
​
3) Reviewer (Validator)
Цель: проверить карточки на фактическую точность относительно контекста, полноту, сложность и формат.​\
- Вход:
state["documents_context"] (обрезается до 2000 символов)\
state["generated_cards"]​
- Выход:
state["review_status"] ∈ {approve, reject}\
state["feedback"]\
​
4) Packer (Anki Packer)
Цель: упаковать финальные карточки в .apkg файл.\
- Вход: state["generated_cards"], state["query"].
- Выход: state["final_filepath"].
​

### Паттерны Multi-Agent Systems
- Router + специализированные агенты

Граф маршрутизирует управление между специализированными компонентами: analyzer → generator → reviewer → packer. Каждый агент решает строго свою задачу.
​
- Critic-in-the-loop (Generator + Reviewer)

reviewer выступает критиком, который либо одобряет, либо возвращает feedback, после чего управление возвращается generator для исправлений.
​
- Human-in-the-loop (interrupt перед packer)

Граф компилируется с interrupt_before=["packer"], что позволяет остановить выполнение перед упаковкой и дать пользователю вручную принять/отклонить результат (внешним кодом через update_state).​

### Инструменты
- Список инструментов определяется в tools_search.py и передается в ReAct агента анализатора как all_tools.
- get_lecture_list: возвращает список лекций из локального json-индекса (используется для “разведения” слишком общего запроса).​
- search_course_materials(query: str): делает векторный поиск по Qdrant (семантический retrieval) и возвращает 5 релевантных чанков с метаданными (source, page).​