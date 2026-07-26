"""
Main Application
"""

from chatbot import HealthcareChatbot
from utils import print_header, print_goodbye

bot = HealthcareChatbot()

print_header()

print("Type 'exit' to quit.\n")

while True:

    question = input("You : ")

    if question.lower() == "exit":
        break

    print("\nAssistant:\n")

    answer = bot.ask(question)

    print(answer)
    print()

print_goodbye()