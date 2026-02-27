#!/bin/bash
# Startup script for the Chatbot MCP server

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Run the server
python -m chatbot_mcp.server
