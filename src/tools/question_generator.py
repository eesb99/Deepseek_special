"""
Math question generator using DeepSeek reasoning models.

This module provides tools for generating math questions with
customizable difficulty, topics, and constraints.
"""

from typing import Dict, Optional
from datetime import datetime
from ..models.base import ModelProvider
from .base import ToolProvider


class QuestionGenerator(ToolProvider):
    """
    Math question generator using DeepSeek reasoning models.

    Features:
    - Difficulty levels: easy, medium, hard, expert
    - Topic specification
    - Age group targeting
    - Customizable question types
    """

    DIFFICULTY_PROMPTS = {
        "easy": "suitable for ages 6-8, using simple arithmetic",
        "medium": "suitable for ages 9-11, requiring 2-3 steps of reasoning",
        "hard": "challenging for ages 10-12, requiring 4-5 steps of careful reasoning",
        "expert": "extremely challenging, would stump most adults, with counterintuitive answer"
    }

    def __init__(self, model_provider: ModelProvider):
        """
        Initialize question generator.

        Args:
            model_provider: ModelProvider instance (e.g., DeepSeekSpecialeProvider)
        """
        self._model = model_provider
        self._total_tokens = 0
        self._total_cost = 0.0
        self._generation_count = 0

    def generate_question(
        self,
        difficulty: str = "medium",
        topic: Optional[str] = None,
        age_range: Optional[str] = None,
        question_type: Optional[str] = None,
        constraints: Optional[str] = None
    ) -> Dict:
        """
        Generate a math question with specified parameters.

        Args:
            difficulty: Question difficulty (easy, medium, hard, expert)
            topic: Specific math topic (algebra, geometry, logic, etc.)
            age_range: Target age range (e.g., "10-12")
            question_type: Type of question (word problem, puzzle, proof, etc.)
            constraints: Additional constraints or requirements

        Returns:
            Dict with:
                - question: The generated question
                - answer: The answer (if included)
                - solution: Step-by-step solution (if included)
                - difficulty: Difficulty level used
                - metadata: Generation metadata
        """
        # Build prompt from parameters
        prompt = self._build_prompt(
            difficulty, topic, age_range, question_type, constraints
        )

        # Call model
        response = self._model.chat([{"role": "user", "content": prompt}])

        # Update statistics
        self._total_tokens += response["usage"]["total_tokens"]
        self._total_cost += response.get("cost", 0.0)
        self._generation_count += 1

        # Extract content
        content = response["content"]

        return {
            "question": content,  # Raw content for simplicity
            "answer": None,  # Could be parsed in future
            "solution": None,  # Could be parsed in future
            "difficulty": difficulty,
            "topic": topic,
            "metadata": {
                "generated_at": datetime.now().isoformat(),
                "model": self._model.model_name,
                "tokens": response["usage"]["total_tokens"],
                "cost": response.get("cost", 0.0),
                "age_range": age_range,
                "question_type": question_type
            }
        }

    def _build_prompt(
        self,
        difficulty: str,
        topic: Optional[str],
        age_range: Optional[str],
        question_type: Optional[str],
        constraints: Optional[str]
    ) -> str:
        """Build generation prompt from parameters."""

        # Base prompt
        prompt_parts = ["Create a math question with the following requirements:\n"]

        # Difficulty
        if difficulty in self.DIFFICULTY_PROMPTS:
            prompt_parts.append(f"- Difficulty: {self.DIFFICULTY_PROMPTS[difficulty]}")

        # Topic
        if topic:
            prompt_parts.append(f"- Topic: {topic}")

        # Age range
        if age_range:
            prompt_parts.append(f"- Target age range: {age_range}")

        # Question type
        if question_type:
            prompt_parts.append(f"- Question type: {question_type}")

        # Constraints
        if constraints:
            prompt_parts.append(f"- Additional constraints: {constraints}")

        # Format instructions
        prompt_parts.append("\nProvide:")
        prompt_parts.append("1. The question")
        prompt_parts.append("2. The answer")
        prompt_parts.append("3. Step-by-step solution showing reasoning")

        return "\n".join(prompt_parts)

    def execute(self, **kwargs) -> Dict:
        """Execute tool (implements ToolProvider interface)."""
        return self.generate_question(**kwargs)

    def get_usage_stats(self) -> Dict:
        """Return cumulative usage statistics."""
        return {
            "total_tokens": self._total_tokens,
            "total_cost": self._total_cost,
            "generations": self._generation_count
        }

    @property
    def tool_name(self) -> str:
        return "question_generator"

    def reset_stats(self):
        """Reset usage statistics to zero."""
        self._total_tokens = 0
        self._total_cost = 0.0
        self._generation_count = 0
