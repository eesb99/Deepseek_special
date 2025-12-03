"""
JSON file-based storage for generated math questions.

Mirrors ConversationStorage pattern but specialized for questions.
Each question stored as individual JSON file with metadata.
"""

import json
import os
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime


class QuestionStorage:
    """
    JSON file-based storage for generated math questions.

    Features:
    - Human-readable format
    - One file per question
    - Git-friendly (easy to see changes)
    - Filtering by difficulty, topic, date
    """

    def __init__(self, base_path: str):
        """
        Initialize question storage.

        Args:
            base_path: Directory path for storing question files
        """
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)

    def _get_file_path(self, question_id: str) -> Path:
        """Get file path for a question ID."""
        return self.base_path / f"{question_id}.json"

    def save(self, question_id: str, data: Dict):
        """
        Save question to JSON file.

        Args:
            question_id: Unique identifier for the question
            data: Question data including question, answer, metadata
        """
        file_path = self._get_file_path(question_id)

        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def load(self, question_id: str) -> Optional[Dict]:
        """Load question from JSON file."""
        file_path = self._get_file_path(question_id)

        if not file_path.exists():
            return None

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError) as e:
            print(f"Error loading question {question_id}: {e}")
            return None

    def list_all(self) -> List[str]:
        """List all question IDs."""
        if not self.base_path.exists():
            return []

        question_ids = []
        for file_path in self.base_path.glob("*.json"):
            question_ids.append(file_path.stem)

        # Sort by modification time (most recent first)
        question_ids.sort(
            key=lambda qid: self._get_file_path(qid).stat().st_mtime,
            reverse=True
        )

        return question_ids

    def delete(self, question_id: str):
        """Delete a question file."""
        file_path = self._get_file_path(question_id)

        if file_path.exists():
            file_path.unlink()

    def exists(self, question_id: str) -> bool:
        """Check if question file exists."""
        return self._get_file_path(question_id).exists()

    def get_summary(self, question_id: str) -> Optional[Dict]:
        """
        Get question summary without loading full content.

        Returns:
            Dict with metadata only
        """
        data = self.load(question_id)
        if not data:
            return None

        metadata = data.get("metadata", {})
        question_text = data.get("question", "")
        preview = question_text[:100] + "..." if len(question_text) > 100 else question_text

        return {
            "question_id": question_id,
            "generated_at": metadata.get("generated_at"),
            "difficulty": data.get("difficulty", "unknown"),
            "topic": data.get("topic", "general"),
            "model": metadata.get("model"),
            "tokens": metadata.get("tokens", 0),
            "cost": metadata.get("cost", 0.0),
            "question_preview": preview
        }

    def list_summaries(self) -> List[Dict]:
        """Get summaries of all questions."""
        summaries = []
        for question_id in self.list_all():
            summary = self.get_summary(question_id)
            if summary:
                summaries.append(summary)
        return summaries

    def filter_by(
        self,
        difficulty: Optional[str] = None,
        topic: Optional[str] = None,
        min_date: Optional[str] = None
    ) -> List[Dict]:
        """
        Filter questions by criteria.

        Args:
            difficulty: Filter by difficulty level
            topic: Filter by topic
            min_date: Filter by minimum generation date (ISO format)

        Returns:
            List of matching question summaries
        """
        all_summaries = self.list_summaries()
        filtered = all_summaries

        if difficulty:
            filtered = [s for s in filtered if s.get("difficulty") == difficulty]

        if topic:
            filtered = [s for s in filtered if s.get("topic") == topic]

        if min_date:
            filtered = [
                s for s in filtered
                if s.get("generated_at", "") >= min_date
            ]

        return filtered
