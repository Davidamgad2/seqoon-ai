import openai
import logging
from typing import Dict, Optional, Literal
from .base import LLMClient, LLMError

logger = logging.getLogger(__name__)


class OllamaClient(LLMClient):
    """Ollama LLM client using OpenAI API compatibility."""

    def __init__(
        self,
        base_url: str = "http://localhost:11434",
        model: str = "gemma3:1b",
        timeout: int = 60,
        max_retries: int = 3,
    ):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout
        self.max_retries = max_retries
        self.client = openai.AsyncOpenAI(
            base_url=f"{self.base_url}/v1",
            api_key="ollama",
        )

    async def generate(
        self,
        prompt: str,
        system: Optional[str] = None,
        response_format: Literal["json_object"] = "json_object",
    ) -> Dict:
        """Generate response from Ollama using OpenAI API with response_format json_object."""
        import asyncio

        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        for attempt in range(self.max_retries + 1):
            try:
                logger.info(
                    f"Ollama OpenAI API call (attempt {attempt + 1}/{self.max_retries + 1})"
                )
                response = await self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    response_format={"type": "json_object"},
                    timeout=self.timeout,
                )
                content = response.choices[0].message.content
                print(f">>>>>>Ollama OpenAI API response: {content}")
                logger.debug(f"Ollama OpenAI API raw content: {content}")
                import json

                parsed = json.loads(content)
                if "answer" in parsed:
                    return parsed
                logger.warning(f"JSON does not contain 'answer': {parsed}")
            except Exception as e:
                logger.error(f"Ollama OpenAI API error: {e}")
                if attempt < self.max_retries:
                    await asyncio.sleep(1)
                    continue
                raise LLMError(f"Ollama OpenAI API error: {e}")
        raise LLMError("Failed to generate valid JSON response after all retries")
