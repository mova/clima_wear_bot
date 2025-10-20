import os
from keys import OPENAI_API_KEY
from langgraph.prebuilt import create_react_agent
from langchain.chat_models import init_chat_model
from langgraph.checkpoint.memory import InMemorySaver
checkpointer = InMemorySaver()

from weather import get_weather

os.environ["OPENAI_API_KEY"] = OPENAI_API_KEY


class ClothingAssistant:
    def __init__(self):
        self.config = {"configurable": {"thread_id": "1"}}

        self.llm = init_chat_model("openai:gpt-4.1")

        self.agent = create_react_agent(
            model=self.llm,
            # tools=[get_weather],
            prompt="You are an assistant, that delivers the weather and recommends the correct clothing for the day, depending on the weather predictions and user feedback. The units in the weather information are metric. Deliver a short weather description and give the clothing recommandation in a seperate bullet list. Start this list with the trouser (shorts/thin linen/jeans/warm pants), the upper body items (shirt/jacket/fleece/parka) and then move to smaller items (sunglasses/hat/scarf/gloves). Only mention the clothing that is needed/relevant.",
            checkpointer=checkpointer,
        )

    def __call__(self, chat_id, location):
        forecast = get_weather(*location)
        response = self.agent.invoke(
            {"messages": [{"role": "user", "content": f"Please provide the weather forecast and clothing recommendations for today. Forecast: {forecast}"}]}, config=self.config
        )
        return(response['messages'][-1].content)

clothing_assistant = ClothingAssistant()