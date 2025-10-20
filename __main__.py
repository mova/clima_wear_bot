
from  telegram import messsage_handler

from llm import clothing_assistant

if __name__ == "__main__":

    output = messsage_handler.read_messages()
    for message in [e['message'] for e in output]:
        messsage_handler(message)


    messsage_handler.save_history()


    for chat_id , user_chat in messsage_handler.chats_dict.items():
        messsage_handler.send(chat_id, clothing_assistant(chat_id, user_chat.location))



    messsage_handler.save_history()