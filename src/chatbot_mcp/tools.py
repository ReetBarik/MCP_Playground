"""MCP tools for chatbot operations."""

from fastmcp import FastMCP
from typing import Optional
from .argo_client import get_argo_client, ArgoClient
from .conversations import get_conversation_manager


def register_tools(mcp: FastMCP, argo_client: Optional[ArgoClient] = None):
    """
    Register chatbot tools with the MCP server.
    
    Args:
        mcp: FastMCP server instance
        argo_client: Optional ArgoClient instance (creates default if None)
    """
    if argo_client is None:
        argo_client = get_argo_client()
    
    conv_manager = get_conversation_manager()
    
    @mcp.tool()
    def start_conversation(
        conversation_id: Optional[str] = None,
        system_prompt: Optional[str] = None,
    ) -> str:
        """
        Start a new conversation session.
        
        Args:
            conversation_id: Optional custom conversation ID (generates UUID if not provided)
            system_prompt: Optional system prompt to set for this conversation
        
        Returns:
            Conversation ID
        """
        return conv_manager.create_conversation(conversation_id, system_prompt)
    
    @mcp.tool()
    def send_message(
        conversation_id: str,
        message: str,
        model: str = "gpt4o",
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> str:
        """
        Send a message in a conversation and get a response from the LLM.
        
        Args:
            conversation_id: Conversation ID (create one with start_conversation if needed)
            message: User message to send
            model: LLM model to use (e.g., "gpt4o", "claudesonnet46", "gemini25pro")
            temperature: Optional sampling temperature (0-2)
            max_tokens: Optional maximum tokens to generate
        
        Returns:
            Assistant's response message
        """
        # Add user message to conversation
        conv_manager.add_message(conversation_id, "user", message)
        
        # Get conversation history in Argo format
        messages = conv_manager.get_messages(conversation_id)
        
        # Call Argo API
        response = argo_client.chat_completion(
            model=model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        
        # Extract response text
        response_text = argo_client.get_chat_response_text(response)
        
        # Save assistant response to conversation
        conv_manager.add_message(conversation_id, "assistant", response_text)
        
        return response_text
    
    @mcp.tool()
    def get_conversation_history(conversation_id: str) -> dict:
        """
        Get the full conversation history.
        
        Args:
            conversation_id: Conversation ID
        
        Returns:
            Dictionary with conversation info and messages
        """
        info = conv_manager.get_conversation_info(conversation_id)
        messages = conv_manager.get_messages(conversation_id)
        
        return {
            "conversation_info": info,
            "messages": messages,
        }
    
    @mcp.tool()
    def list_conversations() -> list:
        """
        List all active conversation IDs.
        
        Returns:
            List of conversation IDs
        """
        return conv_manager.list_conversations()
    
    @mcp.tool()
    def clear_history(conversation_id: str) -> str:
        """
        Clear message history for a conversation (keeps the conversation).
        
        Args:
            conversation_id: Conversation ID
        
        Returns:
            Confirmation message
        """
        conv_manager.clear_history(conversation_id)
        return f"Cleared history for conversation {conversation_id}"
    
    @mcp.tool()
    def delete_conversation(conversation_id: str) -> str:
        """
        Delete a conversation entirely.
        
        Args:
            conversation_id: Conversation ID
        
        Returns:
            Confirmation message
        """
        conv_manager.delete_conversation(conversation_id)
        return f"Deleted conversation {conversation_id}"
