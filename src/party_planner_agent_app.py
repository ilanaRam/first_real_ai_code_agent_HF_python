# ---------------------------
# I use platform HF (Hugging Face) - it is AI platform for many packages that make easy to create, manage and hande agents
# I use a package (class or set of classes) smolagents of the HF that specializes in agents that write and execute Python code snippets,
# offering sandboxed execution for security, local or API-based language models
# ---------------------------
from my_tools import *
from smolagents import CodeAgent
from smolagents import DuckDuckGoSearchTool # it is a class that runs a tool: 'web_search' that reads the web_page and gives only a title, a link and a short piece of text for each result.
from smolagents import VisitWebpageTool # it is a class that runs a tool: 'visit_webpage' that reads the web_page opens the link and reads the whole page, for example a full list of 100 party songs. So it is useful for your playlist.

# package LiteLLMModel is python package of smolagents framework that gives us connector capability, to connect to model.
# to connect to AI company model we need a connector as each AI company "talk" slightly differently.
from smolagents import LiteLLMModel
# to convert custom func to a tool
from smolagents import tool, Tool
from smolagents.memory import ActionStep

# telemetry: records what the agent does and sends it to the Langfuse site
from langfuse import get_client
from openinference.instrumentation.smolagents import SmolagentsInstrumentor

# to load variables from .env file
from dotenv import load_dotenv
# HF (hugging face) is an ai platform that gives a lot of services, login gives ability to get the services. login() asks for a token and waits (spends time) if in future we decide use it we can ommit
# using login() and put the token (KEY) in .env
# We must pay for a HF key (token), in this case we decided to work with Google and use it's model (as it is free) and not a model of HF as we do not pay HF so we dont have it's KEY.
# from huggingface_hub import login
# login()
# to make the agent's work more effective, short, less expensive (less tokens)
KEEP_LAST = 1       # keep the newest step complete
MAX_CHARS = 500     # older observations are cut to this length (Trade off: # If we cut too much (MAX_CHARS too small), Model may forget useful facts. 500 is a good start.)
MAX_STEPS = 8
NUM_RETRIES = 2     # if the model is busy, try again up to 2 times (less time means get to use backup model sooner
MAX_RESULTS = 5
MODEL_TIMEOUT = 30  # seconds to wait for one answer from the model
GEMINI_MODEL_FLASH_LITE = "gemini/gemini-3.1-flash-lite"
BACKUP_GEMINI_MODEL_FLASH_LITE = "gemini/gemini-3.5-flash-lite"

# reads GEMINI_API_KEY from the .env file
load_dotenv()

# for Telemetrics - record all agent does - by sending it ot Langfuse claude that will show it all
# connects to Langfuse with the keys
langfuse = get_client()
# from now on, records every agent step
SmolagentsInstrumentor().instrument()


class MyAgent:
    def __init__(self):
        self.model = None
        self.agent = None
        self.verbosity_level = 0

    def init_agent(self,
                   model_id: str,
                   backup_model_id: str,
                   max_steps: int,
                   verbosity_level: int):

        # We get to work with model - of google, we connect agent to work with model - we do it by connector   The Model (the brain): Gemini, through connector LiteLLM
        self.model = LiteLLMModel(model_id=model_id,
                                  num_retries=NUM_RETRIES,
                                  retry_strategy="exponential_backoff_retry",# wait longer before each new try
                                  timeout=MODEL_TIMEOUT,
                                  fallbacks=[backup_model_id])

        self.agent = CodeAgent(model=self.model,
                               max_steps=max_steps,  # to keep less steps, less expensive
                               step_callbacks=[self.shorten_old_steps], # shorten the memory after each step
                               verbosity_level = verbosity_level,
                               tools=[])  # initiate with empty tools list , then add upon use
        print("Just printing the tools that empty agent already has by default even before we added any tools")

        for t in self.agent.tools:
            print(f"Tool is: {t}, {self.agent.tools[t]}")
        # {'final_answer': <smolagents.default_tools.FinalAnswerTool object at 0x00000288AEFEDB20>}

        # model uses the name to call to the tool in the generated code
        #     key (name) = final_answer     <---- name , final_answer()
        #     value =      FinalAnswerTool  <---- tool

        #     key (name) =  web_search           <---- name , web_search(prompt)
        #     value =       DuckDuckGoSearchTool <---- tool

        #     key (name) =  suggest_menu         <---- name , suggest_menu(occasion)
        #     value =       Tool object (made by @tool)   <---- tool , my custom tool

        # any agent works in the loop: Reasoning -> act -> observe results ...... redo the loop if the result is not good enough
        #                              think     -> write code → run this code  → observe the result → repeat
        # how does it know when to stop the loop? When the model writes" "final_answer("Here are 10 songs: ...")
        # therefore I cannot delete the first and the default dict XXX - I will loose the final_answer tool -> model will have no way to finish, it will run till MAX_STEPS (5) and finish without any
        # good answer

    def add_tools(self, tool_list: list) -> None:
        # 1. save the initial tool stored in the dict by HF smolagents framework
        final_answer = self.agent.tools["final_answer"]

        # 2. create new dict from a list of tools supplied by user
        self.agent.tools = {t.name: t
                            for t in tool_list}
        # 3. return the first and default tool of HF smolagents to the dict
        self.agent.tools["final_answer"] = final_answer


    def shorten_old_steps(self, memory_step: ActionStep) -> None:
        """Runs after every step: shortens long observations of older steps."""
        for step in self.agent.memory.steps:
            if (
                    isinstance(step, ActionStep)
                    and step.step_number <= memory_step.step_number - KEEP_LAST
                    and step.observations
                    and len(step.observations) > MAX_CHARS
            ):
                step.observations = step.observations[:MAX_CHARS] + " ...[shortened]"


    def run_agent(self, prompt):
        # here we run the agent with prompt
        return self.agent.run(prompt)




if __name__ == '__main__':
    # The agent (my App) is built from: the brain (Model) + tools (a web search tool)
    # here we define in clear way what we ask from model and in what format to deliver the results:
    # The Model knows exactly what to deliver, so we see less extra searches = less tokens.
    # If we set agent to use too few tokens (MAX_CHARS too small) - it will be cheaper but the model might not understand us, model may forget useful facts. 500 is a good start.
    agent_class_obj = MyAgent()
    agent_class_obj.init_agent(model_id = GEMINI_MODEL_FLASH_LITE,
                               backup_model_id=BACKUP_GEMINI_MODEL_FLASH_LITE,
                               max_steps = MAX_STEPS,
                               verbosity_level=2)
    # add a tool to perform specific action - our agent will have to search web to find answer to our question that is why we add a tool DuckDuckGoSearchTool
    # if you use smolagents framework to create your agent then it adds to each dict of tools also the tool called: final_answer by default, so smolagents dict never empty.
    # using this line: self.tools.setdefault("final_answer", FinalAnswerTool())
    # So even with tools=[], your agent has 1 tool ---> tools = {"final_answer": FinalAnswerTool}
    # tools is a dict !
    agent_class_obj.add_tools([
                               DuckDuckGoSearchTool(max_results=MAX_RESULTS), # name of this tool is web_search() known to HF smolagents
                               VisitWebpageTool(),
                               suggest_menu,
                               catering_service_tool,
                               SuperheroPartyThemeTool()
                              ])


    # parameters for custom tool (or any other tool) we give in the 'prompt' !!! and then the model when calls the tools decides what parameter to deliver
    prompt = "Give me the best playlist for a party at the Wayne's mansion. The party idea is a 'villain masquerade' theme"

    output = agent_class_obj.run_agent(prompt)
    print("*" * 15 + " OUTPUT "+"*" * 15)
    print(output)
    print("*" * 15 + " THE END " + "*" * 15)

    langfuse.flush()  # send all the data before the program ends

