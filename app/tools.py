import os
from .config import TAVILY_API_KEY
from langchain_core.tools import tool

if TAVILY_API_KEY:
    os.environ["TAVILY_API_KEY"] = TAVILY_API_KEY

try:
    from langchain_tavily import TavilySearchResults
    print("[SYSTEM] Tavily Search Tool Initialized.")
    tavily_tool = TavilySearchResults(max_results=3)
except ImportError:
    # Fallback to community if they haven't run the pip install yet
    from langchain_community.tools.tavily_search import TavilySearchResults
    print("[SYSTEM] Tavily Search Tool Initialized (Fallback).")
    tavily_tool = TavilySearchResults(max_results=3)

# 2. Calculator Tool
@tool
def calculator(expression: str) -> str:
    """
    Evaluates a mathematical expression.
    Input should be a string like '2 * (3 + 4)'.
    """
    print(f"\n[TOOL] Calculator triggered with: {expression}")
    try:
        # Using a restricted eval for basic math
        allowed_chars = "0123456789+-*/(). "
        if all(c in allowed_chars for c in expression):
            result = str(eval(expression, {"__builtins__": None}, {}))
            print(f"[TOOL] Calculation result: {result}")
            return result
        else:
            print("[TOOL] Calculation Error: Invalid characters.")
            return "Error: Invalid characters in expression."
    except Exception as e:
        print(f"[TOOL] Calculation Exception: {e}")
        return f"Error: {e}"

# List of tools to be bound to the LLM
tools = [tavily_tool, calculator]
