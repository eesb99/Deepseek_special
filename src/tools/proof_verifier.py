"""
Mathematical proof verification using DeepSeek reasoning.

This module provides tools for verifying mathematical proofs,
answers, and statements with detailed analysis.
"""

from typing import Dict, Optional
from datetime import datetime
from ..models.base import ModelProvider
from .base import ToolProvider


class ProofVerifier(ToolProvider):
    """
    Mathematical proof verification using DeepSeek reasoning.

    Features:
    - Verify proposed solutions
    - Check proof validity
    - Identify logical gaps
    - Provide step-by-step verification
    """

    VERIFICATION_LEVELS = {
        "basic": "quickly verify if the answer is correct",
        "thorough": "provide detailed step-by-step verification with reasoning",
        "rigorous": "provide rigorous mathematical verification with formal proof"
    }

    def __init__(self, model_provider: ModelProvider):
        """
        Initialize proof verifier.

        Args:
            model_provider: ModelProvider instance
        """
        self._model = model_provider
        self._total_tokens = 0
        self._total_cost = 0.0
        self._verification_count = 0

    def verify_proof(
        self,
        problem: str,
        proposed_answer: Optional[str] = None,
        proposed_proof: Optional[str] = None,
        verification_level: str = "thorough"
    ) -> Dict:
        """
        Verify a mathematical problem, answer, or proof.

        Args:
            problem: The problem statement
            proposed_answer: Proposed answer to verify (optional)
            proposed_proof: Proposed proof to verify (optional)
            verification_level: Level of verification (basic, thorough, rigorous)

        Returns:
            Dict with:
                - verification: Detailed verification analysis
                - metadata: Verification metadata
        """
        # Build verification prompt
        prompt = self._build_verification_prompt(
            problem, proposed_answer, proposed_proof, verification_level
        )

        # Call model
        response = self._model.chat([{"role": "user", "content": prompt}])

        # Update statistics
        self._total_tokens += response["usage"]["total_tokens"]
        self._total_cost += response.get("cost", 0.0)
        self._verification_count += 1

        # Extract content
        content = response["content"]

        return {
            "verification": content,
            "metadata": {
                "verified_at": datetime.now().isoformat(),
                "model": self._model.model_name,
                "tokens": response["usage"]["total_tokens"],
                "cost": response.get("cost", 0.0),
                "verification_level": verification_level
            }
        }

    def _build_verification_prompt(
        self,
        problem: str,
        proposed_answer: Optional[str],
        proposed_proof: Optional[str],
        verification_level: str
    ) -> str:
        """Build verification prompt."""

        prompt_parts = ["Please verify the following:\n"]

        # Problem
        prompt_parts.append(f"**Problem:**\n{problem}\n")

        # Proposed answer
        if proposed_answer:
            prompt_parts.append(f"**Proposed Answer:**\n{proposed_answer}\n")

        # Proposed proof
        if proposed_proof:
            prompt_parts.append(f"**Proposed Proof:**\n{proposed_proof}\n")

        # Verification level
        if verification_level in self.VERIFICATION_LEVELS:
            prompt_parts.append(
                f"\nPlease {self.VERIFICATION_LEVELS[verification_level]}."
            )

        # Instructions
        prompt_parts.append("\nProvide:")
        prompt_parts.append("1. Whether the answer/proof is correct")
        prompt_parts.append("2. Complete step-by-step verification")
        prompt_parts.append("3. The correct answer if different")
        prompt_parts.append("4. Any logical gaps or errors identified")

        return "\n".join(prompt_parts)

    def execute(self, **kwargs) -> Dict:
        """Execute tool (implements ToolProvider interface)."""
        return self.verify_proof(**kwargs)

    def get_usage_stats(self) -> Dict:
        """Return cumulative usage statistics."""
        return {
            "total_tokens": self._total_tokens,
            "total_cost": self._total_cost,
            "verifications": self._verification_count
        }

    @property
    def tool_name(self) -> str:
        return "proof_verifier"

    def reset_stats(self):
        """Reset usage statistics to zero."""
        self._total_tokens = 0
        self._total_cost = 0.0
        self._verification_count = 0
