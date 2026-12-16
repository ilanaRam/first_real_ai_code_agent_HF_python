
from smolagents import tool, Tool


# this is tool class (tool made from a class and not simple function)
class SuperheroPartyThemeTool(Tool):
    name = "superhero_party_theme_generator"
    description = """
    This tool suggests creative superhero-themed party ideas based on a category.
    It returns a unique party theme idea."""

    # here i define the type and the meaning of the input param
    inputs = {
        "category": {
            "type": "string",
            "description": "The type of superhero party (e.g., 'classic heroes', 'villain masquerade', 'futuristic Gotham').",
        }
    }

    output_type = "string"

    def forward(self, category: str):
        themes = {
            "classic heroes": "Justice League Gala: Guests come dressed as their favorite DC heroes with themed cocktails like 'The Kryptonite Punch'.",
            "villain masquerade": "Gotham Rogues' Ball: A mysterious masquerade where guests dress as classic Batman villains.",
            "futuristic gotham": "Neo-Gotham Night: A cyberpunk-style party inspired by Batman Beyond, with neon decorations and futuristic gadgets."
        }
        return themes.get(category.lower(), # this is the key, if it found in dict the value will be returned
                          "Themed party idea not found. Try 'classic heroes', 'villain masquerade', or 'futuristic Gotham'.") # this is what returned if the key was not found

# custom tool to suggest a menu based on the occasion
# How does tool work:
# @tool reads your function and writes a description for the AI model:
# - the function name
# - every parameter (self is a python object and therefore a parameter but the model can't give it so if a function is a tool then delete self) , with its type and its description from the docstring
# Then the model reads this description and decides how to call the tool.
# will be called a name: suggest_menu (as this is the name of the function)
@tool
def suggest_menu(occasion: str) -> str:
    """
    Suggests a menu based on the occasion.
    Args:
        occasion (str): The type of party. One of: "casual", "formal", "superhero".
                        Any other value returns a custom menu.
    Returns:
        str: A short description of the menu.
    """
    if occasion == "casual":
        return "Pizza, snacks, and drinks."
    elif occasion == "formal":
        return "3-course dinner with wine and dessert."
    elif occasion == "superhero":
        return "Buffet with high-energy and healthy food."
    else:
        return "Custom menu for the butler."

@tool
def catering_service_tool(query: str) -> str:
    """
    This tool returns the highest-rated catering service in Gotham City.
    Args:
        query: A search term for finding catering services.
    """
    # Example list of catering services and their ratings
    services = {
        "Gotham Catering Co.": 4.9,
        "Wayne Manor Catering": 4.8,
        "Gotham City Events": 4.7,
    }
    # Find the highest rated catering service (simulating search query filtering)
    best_service = max(services, key=services.get)
    return best_service

