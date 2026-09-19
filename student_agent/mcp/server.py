from .mcp_tools import mcp_tools


class MCPServer:

    def __init__(self):

        self.tools = mcp_tools

    def execute(self, tool_name, *args):

        return self.tools.execute(tool_name, *args)

    def available_tools(self):

        return self.tools.list_tools()


mcp_server = MCPServer()