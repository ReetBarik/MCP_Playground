# Chatbot MCP Server

An MCP (Model Context Protocol) server that provides chatbot functionality powered by the Argo Gateway API. This server enables LLM-powered conversations, paper summarization, and conversation management through MCP tools.

## Features

- **Chatbot Tools**: Send messages, manage conversations, and interact with LLMs
- **Paper Summarization**: Fetch and summarize research papers from arXiv or PDF URLs
- **Conversation Management**: Track conversation history, manage multiple sessions
- **Argo Gateway API Integration**: Uses Argo Gateway API for LLM inference (OpenAI, Anthropic, Google models)

## Prerequisites

- Python 3.10 or higher
- Access to Argonne National Laboratory's Argo Gateway API
- ANL domain account with Argo API access
- Network access to Argo Gateway API endpoints (or proxy setup)

## Installation

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd MCP_Playground
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Install the package in editable mode:**
   ```bash
   pip install -e .
   ```

4. **Set environment variables:**
   ```bash
   export ARGO_USERNAME="your-anl-username"
   export ARGO_ENV="prod"  # Optional: "prod", "dev", or "test" (default: "prod")
   ```

## Setup for Aurora Login Nodes (Proxy Required)

If you're running from Aurora login nodes, you'll need to set up a proxy to access Argo Gateway API:

1. **Start the proxy script:**
   ```bash
   ./setup_argo_proxy.sh
   ```
   This will:
   - Establish an SSH tunnel to `homes.cels.anl.gov`
   - Start the apiproxy on the remote host
   - Forward the proxy port to localhost
   - Automatically find an available port (starting from 8082)

2. **Note the proxy port** displayed by the script (e.g., `8082`, `8083`, etc.)

3. **Set proxy environment variables:**
   ```bash
   export HTTP_PROXY=http://localhost:<PORT>
   export HTTPS_PROXY=http://localhost:<PORT>
   ```
   Replace `<PORT>` with the port number shown by the proxy script.

## Running the Server

**Option 1: Direct connection (if you have network access to Argo API):**
```bash
python3.10 -m chatbot_mcp.server
```

**Option 2: Through proxy (Aurora login nodes):**
```bash
export HTTP_PROXY=http://localhost:8082
export HTTPS_PROXY=http://localhost:8082
python3.10 -m chatbot_mcp.server
```

The server will start and wait for MCP client connections via stdio.

## Testing the Server

Use the interactive test client:

```bash
# Set proxy if needed
export HTTP_PROXY=http://localhost:8082
export HTTPS_PROXY=http://localhost:8082

# Run the interactive client
python3.10 examples/interactive_client.py
```

Once connected, you can:
- Type `list` to see all available tools
- Call tools like: `start_conversation {}`
- Send messages: `send_message {"conversation_id": "your-id", "message": "Hello!"}`
- Summarize papers: `summarize_paper {"url_or_doi": "1706.03762"}`

## Available Tools

### Chatbot Tools

- **`start_conversation`** - Create a new conversation session
  - Optional: `conversation_id`, `system_prompt`
  - Returns: Conversation ID

- **`send_message`** - Send a message and get LLM response
  - Required: `conversation_id`, `message`
  - Optional: `model` (default: "gpt4o"), `temperature`, `max_tokens`
  - Returns: Assistant's response

- **`get_conversation_history`** - Get full conversation history
  - Required: `conversation_id`
  - Returns: Conversation info and messages

- **`list_conversations`** - List all active conversation IDs
  - Returns: List of conversation IDs

- **`clear_history`** - Clear message history for a conversation
  - Required: `conversation_id`
  - Returns: Confirmation message

- **`delete_conversation`** - Delete a conversation entirely
  - Required: `conversation_id`
  - Returns: Confirmation message

### Paper Tools

- **`summarize_paper`** - Fetch and summarize a research paper
  - Required: `url_or_doi` (arXiv ID, arXiv URL, or PDF URL)
  - Optional: `model` (default: "gpt4o"), `max_tokens` (default: 2000)
  - Returns: Summary of the paper

### Utility Tools

- **`echo`** - Echo back a message (for testing)
  - Required: `message`
  - Returns: Echoed message

## Supported Models

The server supports all models available through Argo Gateway API:

- **OpenAI**: gpt35, gpt4, gpt4o, gpt4turbo, gpto1, gpt5, etc.
- **Anthropic**: claudesonnet46, claudeopus46, claudehaiku45, etc.
- **Google**: gemini25pro, gemini25flash

See the Argo API documentation for the complete list of available models.

## Project Structure

```
MCP_Playground/
├── src/chatbot_mcp/          # Main package
│   ├── __init__.py
│   ├── server.py              # MCP server implementation
│   ├── argo_client.py         # Argo Gateway API client
│   ├── conversations.py       # Conversation state management
│   ├── tools.py               # MCP tool implementations
│   ├── resources.py           # MCP resources (placeholder)
│   └── prompts.py             # Prompt templates (placeholder)
├── examples/                  # Example clients
│   ├── test_client.py         # Simple test client
│   └── interactive_client.py  # Interactive REPL client
├── config/                    # Configuration files
│   └── claude_desktop_config.json  # Claude Desktop config template
├── tests/                     # Unit tests
├── setup_argo_proxy.sh        # Proxy setup script for Aurora
├── start_chatbot_mcp.sh       # Server startup script
├── pyproject.toml             # Package configuration
├── requirements.txt           # Python dependencies
└── README.md
```

## Configuration

### Claude Desktop Integration

To use with Claude Desktop, edit your Claude config file (typically `~/.claude.json`) and add:

```json
{
  "mcpServers": {
    "chatbot-mcp": {
      "command": "python3.10",
      "args": ["-m", "chatbot_mcp.server"],
      "env": {
        "ARGO_USERNAME": "your-anl-username",
        "ARGO_ENV": "prod",
        "HTTP_PROXY": "http://localhost:8082",
        "HTTPS_PROXY": "http://localhost:8082"
      }
    }
  }
}
```

Adjust the proxy port if your proxy uses a different port.

## Troubleshooting

### Proxy Connection Issues

- **Connection refused**: Make sure the proxy script is running and the port matches your environment variables
- **404 Not Found**: The proxy is working but endpoint path is wrong - ensure you're using the proxy (localhost) not direct Argo API
- **Port already in use**: The script will automatically try the next available port

### Argo API Issues

- **Authentication errors**: Verify `ARGO_USERNAME` is set correctly
- **Network errors**: Check if you have network access to Argo API or if proxy is configured correctly
- **Model not found**: Check that the model name is correct (see Argo API documentation)

### Paper Fetching Issues

- **arXiv paper not found**: Verify the arXiv ID is correct
- **PDF download fails**: Check the URL is accessible and is a valid PDF

## Development

Install development dependencies:
```bash
pip install -e .[dev]
```

Run tests:
```bash
pytest
```

## License

[Add your license information here]
