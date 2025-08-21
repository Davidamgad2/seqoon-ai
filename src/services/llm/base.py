from abc import ABC, abstractmethod
from typing import Dict, Optional, Literal


class LLMClient(ABC):
    """Abstract base class for LLM communication clients."""

    @abstractmethod
    async def generate(
        self,
        prompt: str,
        system: Optional[str] = None,
        response_format: Literal["json"] = "json",
    ) -> Dict:
        """
        Generate a response from the LLM.

        Args:
            prompt: The user prompt/question
            system: Optional system prompt for context
            response_format: Expected response format (currently only "json")

        Returns:
            Dict containing the parsed JSON response

        Raises:
            LLMError: If generation fails after retries
        """
        pass


class LLMError(Exception):
    """Exception raised when LLM communication fails."""

    pass
