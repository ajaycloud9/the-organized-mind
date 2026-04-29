from anthropic.types import Message
from dotenv import load_dotenv
import os
load_dotenv()

from anthropic import Anthropic
client = Anthropic()

Model = os.getenv("MODEL")
def add_user_message(messages, message):
    user_message = {
        "role": "user", 
        "content": message.content if isinstance(message, Message) else message,
    } 
    messages.append(user_message)

def add_assistant_message(messages, message):
    assistant_message = {
        "role": "assistant", 
        "content": message.content if isinstance(message, Message) else message,
    } 
    messages.append(assistant_message)


def chat(messages, system=None,temprature=0, stop_sequences=[], tools=None):
    params = {
        "model": Model,
        "max_tokens": 1000,
        "messages": messages,
        "temperature": temprature,
        "stop_sequences": stop_sequences,
    }

    if tools:
        params["tools"] = tools
    
    if system:
        params["system"] = system
    
    message = client.messages.create(**params)
    return message
