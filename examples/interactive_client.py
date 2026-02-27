"""Interactive MCP client - keeps server running and lets you call tools repeatedly."""

import asyncio
import json
import sys
import os
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root / "src"))

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def interactive_session():
    """Interactive session with the MCP server."""
    # Set PYTHONPATH so the server can find the module
    env = os.environ.copy()
    env["PYTHONPATH"] = str(project_root / "src")
    
    server_params = StdioServerParameters(
        command="python3.10",
        args=["-m", "chatbot_mcp.server"],
        env=env
    )
    
    print("Connecting to MCP server...")
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            # List available tools
            tools = await session.list_tools()
            print(f"\n✓ Connected! Available tools: {[t.name for t in tools.tools]}")
            print("\nCommands:")
            print("  <tool_name> <args_json>  - Call a tool (e.g., echo {\"message\": \"hello\"})")
            print("  list                      - List all tools")
            print("  help                      - Show this help")
            print("  quit                      - Exit\n")
            
            while True:
                try:
                    # Get user input
                    user_input = input("mcp> ").strip()
                    
                    if not user_input:
                        continue
                    
                    if user_input.lower() in ["quit", "exit", "q"]:
                        print("Goodbye!")
                        break
                    
                    if user_input.lower() == "list":
                        tools = await session.list_tools()
                        print("\nAvailable tools:")
                        for tool in tools.tools:
                            print(f"  - {tool.name}: {tool.description}")
                        print()
                        continue
                    
                    if user_input.lower() == "help":
                        print("\nCommands:")
                        print("  <tool_name> <args_json>  - Call a tool")
                        print("  list                      - List all tools")
                        print("  help                      - Show help")
                        print("  quit                      - Exit\n")
                        continue
                    
                    # Parse tool call: "tool_name {json_args}"
                    parts = user_input.split(None, 1)
                    if len(parts) < 2:
                        print("Error: Usage: <tool_name> <json_args>")
                        print("Example: echo {\"message\": \"hello\"}\n")
                        continue
                    
                    tool_name = parts[0]
                    try:
                        args = json.loads(parts[1])
                    except json.JSONDecodeError as e:
                        print(f"Error: Invalid JSON: {e}\n")
                        continue
                    
                    # Call the tool
                    print(f"Calling {tool_name} with args: {args}")
                    result = await session.call_tool(tool_name, args)
                    
                    # Display result
                    if result.content:
                        for content in result.content:
                            if hasattr(content, 'text'):
                                print(f"Result: {content.text}")
                            else:
                                print(f"Result: {content}")
                    else:
                        print(f"Result: {result}")
                    print()
                    
                except KeyboardInterrupt:
                    print("\nGoodbye!")
                    break
                except Exception as e:
                    print(f"Error: {e}\n")


if __name__ == "__main__":
    try:
        asyncio.run(interactive_session())
    except KeyboardInterrupt:
        print("\nExiting...")
