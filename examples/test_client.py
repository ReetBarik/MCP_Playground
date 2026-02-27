"""Simple MCP client for testing the chatbot server without Claude."""

import asyncio
import json
import sys
import os
from pathlib import Path

# Add project root to Python path so chatbot_mcp can be imported
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root / "src"))

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def test_server():
    """Test the chatbot MCP server."""
    # Configure server parameters
    # Set PYTHONPATH so the server can find the module
    env = os.environ.copy()
    env["PYTHONPATH"] = str(project_root / "src")
    
    server_params = StdioServerParameters(
        command="python3.10",
        args=["-m", "chatbot_mcp.server"],
        env=env
    )
    
    # Connect to server
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            # Initialize the session
            await session.initialize()
            
            # List available tools
            print("Available tools:")
            tools = await session.list_tools()
            for tool in tools.tools:
                print(f"  - {tool.name}: {tool.description}")
            
            # List available resources
            print("\nAvailable resources:")
            resources = await session.list_resources()
            for resource in resources.resources:
                print(f"  - {resource.uri}: {resource.name}")
            
            # Test the echo tool
            print("\nTesting echo tool:")
            result = await session.call_tool("echo", {"message": "Hello from MCP client!"})
            print(f"Result: {result.content[0].text if result.content else result}")


if __name__ == "__main__":
    asyncio.run(test_server())
