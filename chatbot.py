"""
Healthcare Chatbot
"""

import re

from model import healthcare_model
from prompts import (
    medical_chat_prompt,
    general_qa_prompt,
    role_prompt,
    file_analysis_prompt,
    fallback_response,
)


class HealthcareChatbot:

    def __init__(self):
        self.model = healthcare_model

    def ask(self, question, role="Patient"):
        """
        Answer a question. Handles both healthcare and general questions.
        Uses role-based prompting for personalized responses.
        """
        if not question or not question.strip():
            return "Please enter a question."

        # Build the prompt using the general Q&A prompt (handles all question types)
        prompt = general_qa_prompt(question, role)

        try:
            answer = self.model.generate(prompt)

            if answer is None or answer.strip() == "":
                # Fall back to role-based prompt
                prompt = role_prompt(role, question)
                answer = self.model.generate(prompt)

            if answer is None or answer.strip() == "":
                # Fall back to medical chat prompt
                prompt = medical_chat_prompt(question)
                answer = self.model.generate(prompt)

            if answer is None or answer.strip() == "":
                # Ultimate fallback
                return fallback_response(question)

            return answer.strip()

        except Exception as e:
            return f"Error: {str(e)}"

    def analyze_file(self, file_content, question=""):
        """
        Analyze uploaded file content and answer questions about it.
        """
        if not file_content or not file_content.strip():
            return "The uploaded file appears to be empty."

        # Truncate very long content to avoid exceeding model limits
        max_chars = 4000
        if len(file_content) > max_chars:
            file_content = file_content[:max_chars] + "\n... (content truncated)"

        prompt = file_analysis_prompt(file_content, question)

        try:
            answer = self.model.generate(prompt)

            if answer is None or answer.strip() == "":
                return fallback_response(question or "Analyze this file content")

            return answer.strip()

        except Exception as e:
            return f"Error analyzing file: {str(e)}"

    def is_model_loaded(self):
        """Check if the underlying model is loaded."""
        return self.model.is_loaded if self.model else False
