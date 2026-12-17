# telemetry: records what the agent does and sends it to the Langfuse site
from langfuse import get_client
from openinference.instrumentation.smolagents import SmolagentsInstrumentor

from my_agents import MyCodeAgent, MyToolCallAgent
# this file start the application so here we must load all the keys and secrets of the app
# to load variables from .env file
from dotenv import load_dotenv
# 1. read the keys from .env, for exp: reads GEMINI_API_KEY, LANGFUSE KEY, ...
load_dotenv()
# 2. use the key to connects to Langfuse with the keys - to records every agent step
# for Telemetries - record all agent does - by sending it ot Langfuse claude that will show it all
langfuse = get_client()
SmolagentsInstrumentor().instrument()

GEMINI_MODEL_FLASH_LITE = "gemini/gemini-3.1-flash-lite"
BACKUP_GEMINI_MODEL_FLASH_LITE = "gemini/gemini-3.5-flash-lite"


def code_agent():
    my_code_agent = MyCodeAgent()
    my_code_agent.init_agent(model_id=GEMINI_MODEL_FLASH_LITE,
                             backup_model_id=BACKUP_GEMINI_MODEL_FLASH_LITE)

    # parameters for custom tool (or any other tool) we give in the 'prompt' !!! and then the model when calls the tools decides what parameter to deliver
    prompt = "Give me the best playlist for a party at the Wayne's mansion. The party idea is a 'villain masquerade' theme"
    try:
        output = my_code_agent.run_agent(prompt)
        return output
    finally:
        langfuse.flush()  # send all the data before the program ends


def tool_calling_agent():
    my_tool_calling_agent = MyToolCallAgent()
    my_tool_calling_agent.init_agent(model_id=GEMINI_MODEL_FLASH_LITE,
                                     backup_model_id=BACKUP_GEMINI_MODEL_FLASH_LITE)

    prompt = "Search for the best music recommendations for a party at the Wayne's mansion."
    try:
        output = my_tool_calling_agent.run_agent(prompt)
        return output
    finally:
        langfuse.flush()  # send all the data before the program ends


def print_output(output) -> None:
    print("*" * 15 + " OUTPUT " + "*" * 15)
    print(output)
    print("*" * 15 + " THE END " + "*" * 15)



if __name__ == '__main__':
    print_output(code_agent())
    # print_output(tool_calling_agent())