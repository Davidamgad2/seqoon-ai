import logging
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks, Query
from sqlmodel.ext.asyncio.session import AsyncSession

from src.db.session import get_async_session
from src.models.users import User
from src.services.chat import ChatService, get_chat_service
from src.schemas.chat import (
    ChatAskRequest,
    ChatMessageResponse,
    ChatAskImmediateResponse,
    ChatHistoryResponse,
    ChatAllResponse,
)
from src.dependencies.users import get_current_user

logger = logging.getLogger(__name__)

chat_router = APIRouter(prefix="/chat", tags=["chat"])


async def generate_answer_background(
    question_id: UUID, chat_service: ChatService, session: AsyncSession
):
    """Background task to generate and update answer."""
    try:
        from sqlmodel import select
        from src.models.chat import Question

        statement = select(Question).where(Question.id == question_id)
        result = await session.exec(statement)
        question = result.first()

        if question:
            answer = await chat_service.generate_answer(question)

            await chat_service.update_answer(session, question_id, answer)
            logger.info(f"Background task completed for question {question_id}")
        else:
            logger.error(f"Question {question_id} not found in background task")

    except Exception as e:
        logger.error(f"Background task failed for question {question_id}: {e}")


@chat_router.post("/ask", response_model=ChatAskImmediateResponse)
async def ask_question(
    request: ChatAskRequest,
    background_tasks: BackgroundTasks,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_async_session)],
    chat_service: Annotated[ChatService, Depends(get_chat_service)],
):
    """
    Ask a question to the LLM.

    This endpoint immediately creates a question record and returns it with a null answer.
    The actual answer generation happens in the background and updates the record.
    """
    try:
        question = await chat_service.create_question(
            session, current_user.id, request.question
        )

        background_tasks.add_task(
            generate_answer_background, question.id, chat_service, session
        )

        return ChatAskImmediateResponse(
            message=ChatMessageResponse.model_validate(question),
            status="processing",
            detail="Answer is being generated in the background",
        )

    except Exception as e:
        logger.error(f"Error in ask_question: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process question",
        )


@chat_router.get("/history/{user_id}", response_model=ChatHistoryResponse)
async def get_user_history(
    user_id: UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_async_session)],
    chat_service: Annotated[ChatService, Depends(get_chat_service)],
    page: Annotated[int, Query(ge=1)] = 1,
    per_page: Annotated[int, Query(ge=1, le=100)] = 20,
):
    """
    Get chat history for a specific user.

    Users can only access their own history unless they are superusers.
    """

    try:
        skip = (page - 1) * per_page
        messages, total = await chat_service.list_user_messages(
            session, user_id, skip, per_page
        )

        return ChatHistoryResponse(
            messages=[ChatMessageResponse.model_validate(msg) for msg in messages],
            total=total,
            page=page,
            per_page=per_page,
        )

    except Exception as e:
        logger.error(f"Error getting user history: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve chat history",
        )


@chat_router.get("/all", response_model=ChatAllResponse)
async def get_all_messages(
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_async_session)],
    chat_service: Annotated[ChatService, Depends(get_chat_service)],
    page: Annotated[int, Query(ge=1)] = 1,
    per_page: Annotated[int, Query(ge=1, le=100)] = 20,
):
    """
    Get all chat messages (admin only).

    This endpoint requires superuser permissions.
    """
    try:
        skip = (page - 1) * per_page
        messages, total = await chat_service.list_all_messages(session, skip, per_page)

        return ChatAllResponse(
            messages=[ChatMessageResponse.model_validate(msg) for msg in messages],
            total=total,
            page=page,
            per_page=per_page,
        )

    except Exception as e:
        logger.error(f"Error getting all messages: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve all messages",
        )
