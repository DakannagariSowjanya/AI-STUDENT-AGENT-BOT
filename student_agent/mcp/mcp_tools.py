from .calculator_tool import calculator_tool
from .pdf_tool import pdf_search_tool


class MCPTools:

    def __init__(self):

        self.tools = {

            "calculator": calculator_tool,
            "pdf_search": pdf_search_tool

        }

    def list_tools(self):

        return list(self.tools.keys())

    def execute(self, tool_name, *args):

        if tool_name not in self.tools:

            return {
                "status": "error",
                "message": f"Tool '{tool_name}' not found."
            }

        return self.tools[tool_name](*args)


mcp_tools = MCPTools()