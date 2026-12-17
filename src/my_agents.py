# ---------------------------
# I use platform HF (Hugging Face) - it is AI platform for many packages that make easy to create, manage and hande agents
# I use a package (class or set of classes) smolagents of the HF that specializes in agents that write and execute Python code snippets,
# offering sandboxed execution for security, local or API-based language models
# ---------------------------
from smolagents import DuckDuckGoSearchTool # it is a class that runs a tool: 'web_search' that reads the web_page and gives only a title, a link and a short piece of text for each result.
from smolagents import VisitWebpageTool # it is a class that runs a tool: 'visit_webpage' that reads the web_page opens the link and reads the whole page, for example a full list of 100 party songs. So it is useful for your playlist.

from smolagents import CodeAgent, ToolCallingAgent
# package LiteLLMModel is python package of smolagents framework that gives us connector capability, to connect to model.
# to connect to AI company model we need a connector as each AI company "talk" slightly differently.
from smolagents import LiteLLMModel
from smolagents.memory import ActionStep

from my_tools import suggest_menu, catering_service_tool, SuperheroPartyThemeTool
# for abstract class and methods that are not implemented by parent but must be implemented by child class
from abc import ABC, abstractmethod


# HF (hugging face) is an ai platform that gives a lot of services, login gives ability to get the services. login() asks for a token and waits (spends time) if in future we decide use it we can ommit
# using login() and put the token (KEY) in .env
# We must pay for a HF key (token), in this case we decided to work with Google and use it's model (as it is free) and not a model of HF as we do not pay HF so we dont have it's KEY.

# to make the agent's work more effective, short, less expensive (less tokens)
KEEP_LAST = 1       # keep the newest step complete
MAX_CHARS = 2000
MAX_STEPS = 8
NUM_RETRIES = 2     # if the model is busy, try again up to 2 times (less time means get to use backup model sooner
MODEL_TIMEOUT = 30  # seconds to wait for one answer from the model
MAX_RESULTS = 5

# abstract class as it contains a method create_agent() that each agent (of different type) must implement by itself
class MyBaseAgent(ABC):
    def __init__(self):
        self.model = None
        self.agent = None

    def init_agent(self,
                   model_id: str,
                   backup_model_id: str):
        # We get to work with model - of google, we connect agent to work with model - we do it by connector   The Model (the brain): Gemini, through connector LiteLLM
        self.model = LiteLLMModel(model_id=model_id,
                                  num_retries=NUM_RETRIES,
                                  retry_strategy="exponential_backoff_retry",  # wait longer before each new try
                                  timeout=MODEL_TIMEOUT,
                                  fallbacks=[backup_model_id])
        self.agent = self.create_agent()

    @abstractmethod
    def create_agent(self):
        """Each child class must write (implement) its own create_agent() according to agent type"""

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


class MyCodeAgent(MyBaseAgent):
    def create_agent(self) -> CodeAgent:
        return CodeAgent(model=self.model,
                         max_steps=MAX_STEPS,  # to keep less steps, less expensive
                         instructions="Always print the tool results that you need to read in the next step. "
                                       "When you search the web, use only facts that you found in the results. Do not invent them.",
                         step_callbacks=[self.shorten_old_steps], # shorten the memory after each step
                         verbosity_level=1,
                         tools=[
                                DuckDuckGoSearchTool(max_results=MAX_RESULTS),  # name of this tool is web_search() known to HF smolagents
                                VisitWebpageTool(),
                                suggest_menu,
                                catering_service_tool,
                                SuperheroPartyThemeTool()
                               ])  # initiate with empty tools list , then add upon use

class MyToolCallAgent(MyBaseAgent):
    def create_agent(self) -> ToolCallingAgent:
        return ToolCallingAgent(model=self.model,
                                 max_steps=MAX_STEPS,  # to keep less steps, less expensive
                                 instructions="When you search the web, use only facts that you found in the results. Do not invent them.",
                                 step_callbacks=[self.shorten_old_steps], # shorten the memory after each step
                                 verbosity_level=1,
                                 tools=[
                                        DuckDuckGoSearchTool(max_results=MAX_RESULTS),  # name of this tool is web_search() known to HF smolagents
                                        VisitWebpageTool()
                                       ])  # initiate with empty tools list , then add upon use