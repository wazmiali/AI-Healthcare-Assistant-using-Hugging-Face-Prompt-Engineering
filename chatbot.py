"""
Healthcare Chatbot
"""

from model import healthcare_model
from prompts import medical_chat_prompt


class HealthcareChatbot:

    def ask(self, question):

        prompt = medical_chat_prompt(question)

        answer = healthcare_model.generate(prompt)

        return answer