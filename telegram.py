
from dataclasses import dataclass, field
import requests
import sys
import urllib
import json
from keys import TELEGRAM_API_KEY, OPENWEATHERMAP_API_KEY
import yaml
from pathlib import Path
from llm import clothing_assistant

URL = "https://api.telegram.org/bot{}/".format(TELEGRAM_API_KEY)




@dataclass
class UserChat:
    chat_id: int
    messages: dict[int,str] = field(default_factory=dict)
    location: tuple[float, float] | None = None


class MessageHandler:
    def __init__(self):
        
        self.chats_dict: dict[int, UserChat] = {}
        self.hist_file = Path("chat_history.yaml")
        if not self.hist_file.exists():
            return
        with open(self.hist_file, 'r') as f:
            saved_chats = yaml.safe_load(f)
        if saved_chats is not None:
            self.chats_dict = {chat_id: UserChat(**chat) for chat_id, chat in saved_chats.items()}

    def save_history(self):
        with open(self.hist_file, 'w') as f:
            out_d = {chat_id: chat.__dict__ for chat_id, chat in self.chats_dict.items()}
            yaml.safe_dump(out_d, f)

    def send(self, chat_id, text):
        url = URL + "sendmessage?text={}&chat_id={}".format(urllib.parse.quote(text), chat_id)
        requests.get(url)

    def start_chat(self, chat_id):
        self.chats_dict[chat_id] = UserChat(chat_id)

    def read_messages(self):
        response = requests.get(URL + "getUpdates")
        content = response.content.decode("utf8")
        data = json.loads(content)
        if not data["ok"]:
            return "Error: {}".format(data)
        return data['result']

    def __call__(self, message):
        assert message['from']['is_bot'] == False
        chat_id = message['chat']['id']

 
        
        processed = False
        if 'entities' in message:
            if message['text'] == '/start':
                if chat_id in self.chats_dict:
                    return
                self.start_chat(chat_id)
                self.send(chat_id, "Welcome to wheaterman! Please send me your location so i can provide you with the weather information.")
                processed = True


        if chat_id not in self.chats_dict:
            self.send(chat_id, "Chat not started. Please send `/start` to initiate the chat.")
            return
        
        user_chat = self.chats_dict[chat_id]

        # skip already processed messages
        if chat_id in self.chats_dict:
            if message['message_id'] in user_chat.messages:
                return

        if 'entities' in message:
            if message['text'] == '/forecast':
                location = user_chat.location
                if location is None:
                    self.send(chat_id, "Please send me your location first.")
                else:
                    self.send(chat_id, clothing_assistant(chat_id, user_chat.location))
                processed = True

        
        if 'location' in message:
            location = message['location']
            user_chat.location = location['latitude'], location['longitude']
            self.send(chat_id, "Location received. Thank you!")
            processed = True

        if processed:
            user_chat.messages[message['message_id']] = message
        if not processed:
            self.send(chat_id,"Message behavior not implemented yet.")
            # raise ValueError(f"Message behavior not implemented yet. {chat_id} {message}")

messsage_handler = MessageHandler()
