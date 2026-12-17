# Learning notes: AI agents with smolagents

## Q1: What is the difference between the model and the agent?

**A:** The **model** is the brain:

- It reads the prompt and analyzes it.
- It thinks and chooses which tools to run and with which input parameters.
- It decides if the result is good enough to stop the loop.
- It generates a command for the agent to run (Python code or JSON text).
- But it has no executing capabilities: it cannot run anything by itself.

The **agent** is like an app that ties everything together:

- It performs the actions by running the tools.
- It runs the loop: **Reason → Act (run tools) → Observe** the results, and repeats the loop if the result is not good enough.
- It connects brain + tools + memory + the user's prompt into one application.

**In one line:** the model decides, the agent does.

---

## Q2: Who decides which tool to use and which value to send to it: you or the model?

**A:** The **model** decides. It is the brain:

- It decides which tool to run and which values to send as input parameters.
- It writes a command for the agent (Python code or JSON text).
- The agent runs the command and gives the results back to the model.
- The model then decides if the results are good enough to stop the loop.

You (the programmer) can help the model decide better with:

- A clearly written **prompt** (the task).
- A well-written **docstring** for each tool (what it does and its allowed values).

---

## Q3: Your agent was created with `tools=[]`. How many tools does it have? What are their names? What is the type of the tools list?

**A:** In smolagents, the agent keeps its tools in a **dictionary** (`dict`), not a list. Even with `tools=[]`, it already has **1 tool: `final_answer`**, which smolagents adds by default. This tool lets the model stop the loop.

> Checked in smolagents 1.26: `type(agent.tools)` is `dict`, and `list(agent.tools)` is `['final_answer']`.

**How the loop stops with `final_answer`:**

1. smolagents adds `final_answer` when the agent is created, so the model always has a way to stop.
2. The model writes the "stop command": `final_answer("...")`.
3. The agent runs it, sees that it is the final answer, and stops the loop.
4. `agent.run()` ends and returns the text you passed to `final_answer`. This is your output.

**The second way the loop stops: `max_steps`**

- If the model does not call `final_answer` within `max_steps` steps, the agent stops anyway.
- The default is 20 steps. In my agent I set `max_steps=5`.
- When this happens, smolagents asks the model one last time to write an answer from what it has so far, without running more tools. That answer is usually not as good.

---

## Q4: In my code I wrote `self.model = LiteLLMModel(model_id=model_id)`. What does `LiteLLMModel` do? Why do I need it?

**A:** smolagents is a Python package (framework) for building agents. Inside it there is a **class**, `LiteLLMModel`, that acts as a **connector** between the agent and the model.

- It uses another library, **LiteLLM**, which works like a translator: the agent talks to it in one standard way, and LiteLLM translates for each AI company.
- This gives access to 100+ LLM providers (for example Google Gemini, Anthropic Claude, OpenAI, Azure, Bedrock).
- To switch models, I change only one line: the `model_id`.
- LiteLLM is installed separately: `.venv\Scripts\python.exe -m pip install litellm`

To connect a model, the agent needs 2 things:

1. **`model_id`**: the name, in the format `"provider/model"`, for example `"gemini/gemini-3.5-flash-lite"`.
2. **The API key**: I keep it in a `.env` file (`GEMINI_API_KEY=...`), never in the code. I use Google Gemini because it has a free tier (free, with usage limits).

---

## Q5: What is wrong in this line: `my_agent.add_tools([suggest_menu("formal")])`?

**A:** There are 2 problems:

**1. The parentheses `( )` run the tool right now.**

`add_tools()` expects a **tool object**: the function itself, with its name, docstring and types. The agent shows these to the model, and the model uses the tool's name to write a command later.

- `suggest_menu` (without `( )`) = the tool object ✅
- `suggest_menu("formal")` (with `( )`) = an attempt to run the tool right now. The result is not a tool: it is the tool's return value, a string (`-> str`), for example `"3-course dinner with wine and dessert."` ❌

So the agent gets a piece of text instead of a tool, and the model has nothing to call.

**2. The value `"formal"` should not be chosen by me.**

- The model decides which tool to call and which values to send.
- It decides from its understanding of the prompt (the task the user asked for) and the docstring.

**Correct:**

```python
my_agent.add_tools([suggest_menu])
```

**Remember:** the model writes the command, and the agent runs it later.

---

## Q6: What is the type of `agent.tools`? a) list b) dictionary c) string. What is the key, and what is the value?

**A:** **b) dictionary** (`dict`).

|       | What it is | Who uses it |
|-------|------------|-------------|
| **Key** | The tool name, e.g. `"web_search"` | The model uses the name to write a command for the agent |
| **Value** | The tool object, e.g. `<DuckDuckGoSearchTool object>` | The agent uses the object to run the command |

### Why doesn't the agent simply run the command that the model wrote?

**The problem:** the model writes text:

```python
web_search("party songs")
```

For Python, `web_search` is just a name. Python asks: *"What is `web_search`? I don't know it."* Without help, the code crashes:

```
NameError: name 'web_search' is not defined
```

**The solution: the dictionary.** Before it runs the model's code, the agent gives Python the dictionary:

```
"web_search"  →  <DuckDuckGoSearchTool object>
```

Now Python knows that `web_search` = this object. So it runs the object, which runs its `forward()` method (the tool's real code).

**Both are needed:**

| Part | Role |
|------|------|
| The model's command | Says **what** to do: which tool, which value |
| The dictionary | Says **who** does it: connects the name to the real object |

**A simple comparison: contacts in your phone 📱**

- You say: *"Call Mom."* → this is the **command** (a name).
- The phone looks in contacts: Mom → 054-1234567 → this is the **dictionary**.
- The phone calls the number → the **tool object runs**.

Without contacts, the phone doesn't know who "Mom" is.

---

## Q7: How does a custom tool become callable?

**A:** The moment we put `@tool` on top of the function, it is not a plain function any more: **`@tool` returns an object**.

`@tool` is a function (a **decorator**) from smolagents. It builds a new class called `SimpleTool`, which inherits from `Tool`, and fills in what the agent needs:

| Field | Where it comes from |
|-------|---------------------|
| `name` | The function name, e.g. `"suggest_menu"` |
| `description` | The first part of the docstring (the summary line) |
| `inputs` | The function's arguments: their names, type hints, and the descriptions from the docstring's `Args:` section |
| `output_type` | The return type hint, e.g. `-> str` becomes `"string"` |
| `forward` | My function's code |

> Checked in smolagents 1.26: `type(suggest_menu).__name__` is `SimpleTool`, and it is an instance of `Tool`.

**What `@tool` does, simplified:**

```python
def tool(tool_function):
    # 1. create a NEW class that inherits from Tool
    class SimpleTool(Tool):
        ...

    # 2. fill in the 4 things listed above
    SimpleTool.name        = "suggest_menu"
    SimpleTool.description = "Suggests a menu..."
    SimpleTool.inputs      = {...}
    SimpleTool.output_type = "string"

    # 3. YOUR function becomes the forward method
    SimpleTool.forward = tool_function

    # 4. return an OBJECT of this class
    return SimpleTool()
```

So after `@tool`: `suggest_menu` = a `SimpleTool` object. Now it is the same kind of thing as `DuckDuckGoSearchTool`:

- `SimpleTool` inherits from `Tool`, so it gets `__call__` from `Tool`.
- `forward` = my function.

**What happens when the agent runs the model's command:**

```
suggest_menu("formal")
    ↓
Tool.__call__
    ↓
self.forward("formal")   ← my function runs here
```

**All we need is there:**

- The **name** goes into the dictionary, so the model can write a command.
- The **object** (thanks to `@tool`) lets the agent call it.

**Note:** the values (like `"formal"`) do not come from `inputs`. `inputs` only **describes** the arguments. The model chooses the values later, from the prompt and the docstring.

---

## Q8: Why can't a tool function have `self` as a parameter?

**A:** `@tool` must explain every parameter to the model: its type and its description. The model then gives a value to every tool parameter.

- `self` is a Python object (the class instance), not a value the model can write in text.
- It has no type hint and no description in the docstring, so `@tool` cannot explain it, and the model would not know what to send.
- Normally Python fills in `self` by itself when you call a method on an object. In a tool, the model writes the call, and it cannot create a Python object from text.

> Checked in smolagents 1.26: `@tool` on a method with `self` fails with `TypeHintParsingException: Argument self is missing a type hint`.

**What to do instead:**

- Write the tool as a normal function (not inside a class), with `@tool`, or
- Write a class that inherits from `Tool`. There, `self` in `forward(self, ...)` is fine, because smolagents knows to skip it, and the model sees only the real inputs:

```python
from smolagents import Tool


class MenuTool(Tool):
    name = "suggest_menu"
    description = "Suggests a menu."
    inputs = {"occasion": {"type": "string", "description": "The type of party."}}
    output_type = "string"

    def forward(self, occasion: str) -> str:
        return f"menu for {occasion}"
```

---

## Q9: `DuckDuckGoSearchTool` has no `__call__` method. So how does `web_search("songs")` run its `forward` method?

**A:** Through **inheritance**. `DuckDuckGoSearchTool` inherits from the `Tool` class, and `Tool` works like a **contract**:

- `Tool` gives the `__call__` method to every tool. `DuckDuckGoSearchTool` doesn't need its own, because it inherits it.
- Each tool must give its own `forward()` method: the real work (here, the web search).
- `Tool.__call__` calls `self.forward(...)`. So:

```
web_search("songs")
    ↓
Tool.__call__            ← inherited from Tool
    ↓
self.forward("songs")    ← DuckDuckGoSearchTool's own search code runs here
```

> Checked in smolagents 1.26: `__call__` comes from `Tool.__call__`, and `forward` is defined in `DuckDuckGoSearchTool`.

The contract also requires **4 attributes**, so the model knows how to use the tool:

| Attribute | In `DuckDuckGoSearchTool` |
|-----------|---------------------------|
| `name` | `"web_search"`: the model uses it to write the command |
| `description` | `"Performs a duckduckgo web search based on your query..."`: tells the model what the tool does |
| `inputs` | `query` (string): describes the argument |
| `output_type` | `"string"` |

**Note:** in a class like `DuckDuckGoSearchTool`, the developer writes these 4 attributes by hand in the class. With `@tool`, smolagents builds them from the function name, docstring and type hints. Either way, the values (like `"songs"`) come from the model, based on the prompt.

---

## Q10: When we add a tool to the agent's tools, when can we use `()` and when can't we?

**A:** Let's remember: **we must deliver a tool object!**

| Kind of tool | What to write | Why |
|--------------|---------------|-----|
| Class tool (e.g. `DuckDuckGoSearchTool`) | **With `()`**: `DuckDuckGoSearchTool()` or `DuckDuckGoSearchTool(max_results=5)` | A class is only a blueprint. `()` creates the object from it. |
| Function tool (with `@tool`) | **Without `()`**: `suggest_menu` | `@tool` already made it an object. With `()`, we would run the function and add its result (a `str`, from the return type hint) instead of the tool. |

---

## Q11: When should I use `ToolCallingAgent` and when `CodeAgent`?

**A:** Use `ToolCallingAgent` for simple actions (call a tool and get the result), and `CodeAgent` when the agent must work with the results (combine, calculate, filter or compare).

---

## Q12: When should we add instructions to the agent, and when should we put them in the prompt?

**A:** We add instructions to the agent (`instructions=...`) when they are relevant to all the tasks and prompts this agent gets. If an instruction is only for one specific task, we put it in the prompt.

Instructions about one tool go in the tool itself: every tool we write must have a docstring that explains what the tool does, which inputs it gets (and their allowed values), and what output it returns. In a class tool, we write this in `description`, `inputs` and `output_type`.

---

## Q13: What is an abstract class, and what is `ABC`?

**A:** An **abstract class** is a parent class that we can't create an object from. It has at least one **abstract method**: a method that the parent only declares, and each child class must implement.

`ABC` (Abstract Base Class) is Python's class for this, from the `abc` module. We need **both** parts:

- `(ABC)`: the class inherits from `ABC`, so Python checks the abstract methods.
- `@abstractmethod`: marks each method that the child must implement.

An abstract class can also have normal methods. The children get them from the parent and don't need to write them again.

**Example from my code** (`src/my_agents.py`, shortened):

```python
from abc import ABC, abstractmethod


class MyBaseAgent(ABC):
    def init_agent(self, model_id: str, backup_model_id: str):
        self.model = LiteLLMModel(model_id=model_id, ...)
        self.agent = self.create_agent()   # runs the child's method

    @abstractmethod
    def create_agent(self):
        """Each child class must write (implement) its own create_agent() according to agent type"""

    def run_agent(self, prompt):           # normal method: the children get it
        return self.agent.run(prompt)


class MyCodeAgent(MyBaseAgent):
    def create_agent(self) -> CodeAgent:
        return CodeAgent(model=self.model, ...)


class MyToolCallAgent(MyBaseAgent):
    def create_agent(self) -> ToolCallingAgent:
        return ToolCallingAgent(model=self.model, ...)
```

Both agents share the same `init_agent()` and `run_agent()`. Only `create_agent()` is different, because each child creates another type of agent.

**What happens if a child forgets `create_agent()`?** Python gives an error as soon as we try to create the object:

```
TypeError: Can't instantiate abstract class MyCodeAgent without an implementation for abstract method 'create_agent'
```

We get the same error if we try to create the parent itself with `MyBaseAgent()`.
