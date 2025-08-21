import logging
from typing import List, Optional, Tuple
from uuid import UUID
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from src.models.chat import Question
from src.services.llm import LLMClient, LLMError
from src.core.config import settings

logger = logging.getLogger(__name__)


class ChatService:
    """Service layer for chat operations."""

    def __init__(self, llm_client: LLMClient):
        self.llm_client = llm_client

    async def create_question(
        self, session: AsyncSession, user_id: UUID, question_text: str
    ) -> Question:
        """Create a new question record."""
        question = Question(question=question_text, sender_id=user_id)
        session.add(question)
        await session.commit()
        await session.refresh(question)
        logger.info(f"Created question {question.id} for user {user_id}")
        return question

    async def update_answer(
        self, session: AsyncSession, question_id: UUID, answer: str
    ) -> Optional[Question]:
        """Update the answer for a question."""
        try:
            statement = select(Question).where(Question.id == question_id)
            result = await session.exec(statement)
            question = result.first()

            if question:
                question.answer = answer
                session.add(question)
                await session.commit()
                await session.refresh(question)
                logger.info(f"Updated answer for question {question_id}")
                return question
            else:
                logger.warning(f"Question {question_id} not found for answer update")
                return None
        except Exception as e:
            logger.error(f"Error updating answer for question {question_id}: {e}")
            await session.rollback()
            return None

    async def list_user_messages(
        self, session: AsyncSession, user_id: UUID, skip: int = 0, limit: int = 50
    ) -> Tuple[List[Question], int]:
        """Get paginated messages for a specific user."""
        count_statement = select(Question).where(Question.sender_id == user_id)
        count_result = await session.exec(count_statement)
        total = len(count_result.all())

        statement = (
            select(Question)
            .where(Question.sender_id == user_id)
            .order_by(Question.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        result = await session.exec(statement)
        messages = result.all()

        logger.info(f"Retrieved {len(messages)} messages for user {user_id}")
        return messages, total

    async def list_all_messages(
        self, session: AsyncSession, skip: int = 0, limit: int = 50
    ) -> Tuple[List[Question], int]:
        """Get paginated messages for all users (admin only)."""
        count_statement = select(Question)
        count_result = await session.exec(count_statement)
        total = len(count_result.all())

        statement = (
            select(Question)
            .order_by(Question.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        result = await session.exec(statement)
        messages = result.all()

        logger.info(f"Retrieved {len(messages)} messages (admin view)")
        return messages, total

    async def generate_answer(self, question: Question) -> str:
        """Generate answer using LLM client."""
        try:
            system_prompt = (
                "You are a helpful AI assistant. Provide clear, accurate, and helpful responses. "
                "Always respond in valid JSON format with the following structure: "
                '{"answer": "your detailed response here"}'
            )

            user_prompt = f"Question: {question.question}\n\nPlease provide a helpful answer in JSON format."

            result = await self.llm_client.generate(
                prompt=user_prompt,
                system=system_prompt,
            )
            return result.get("answer", "Unable to generate answer")
        except LLMError as e:
            logger.error(f"LLM error for question {question.id}: {e}")
            return f"Error generating answer: {str(e)}"
        except Exception as e:
            logger.error(
                f"Unexpected error generating answer for question {question.id}: {e}"
            )
            return "Unable to generate answer due to technical error"


def get_chat_service() -> ChatService:
    """Factory function to create ChatService with configured LLM client."""
    from src.services.llm import OllamaClient

    llm_client = OllamaClient(
        base_url=settings.OLLAMA_BASE_URL,
        model=settings.OLLAMA_MODEL,
        timeout=settings.LLM_TIMEOUT,
        max_retries=settings.LLM_MAX_RETRIES,
    )

    return ChatService(llm_client)
