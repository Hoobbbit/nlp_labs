from typing import TypedDict, List, Optional
from pydantic import BaseModel, Field

class AnkiCard(BaseModel):
    front: str = Field(description="Вопрос на лицевой стороне карточки")
    back: str = Field(description="Ответ на обратной стороне")
    tags: List[str] = Field(description="Теги, например ['Lecture1', 'ViT']")

class CardSet(BaseModel):
    cards: List[AnkiCard]

class ReviewResult(BaseModel):
    status: str = Field(description="Вердикт: 'approve' или 'reject'")
    feedback: str = Field(description="Что исправить, если reject. Или 'OK', если approve")

class PrepState(TypedDict):
    query: str                # Запрос пользователя 
    documents_context: str    # Найденный текст из Qdrant
    generated_cards: List[dict] # Сгенерированные карточки
    feedback: str             # Фидбек от ревьюера 
    retry_count: int          # Чтобы не зациклиться
    final_filepath: str       # Путь к итоговому файлу
    review_status: str        # статус принятия карточек