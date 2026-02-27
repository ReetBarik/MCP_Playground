"""Conversation state management for the chatbot."""

import uuid
from typing import List, Dict, Optional
from datetime import datetime


class ConversationManager:
    """Manages conversation state and history."""
    
    def __init__(self):
        """Initialize conversation manager with empty storage."""
        self._conversations: Dict[str, Dict] = {}
    
    def create_conversation(
        self,
        conversation_id: Optional[str] = None,
        system_prompt: Optional[str] = None,
    ) -> str:
        """
        Create a new conversation.
        
        Args:
            conversation_id: Optional custom ID, otherwise generates UUID
            system_prompt: Optional system prompt for the conversation
        
        Returns:
            Conversation ID
        """
        if conversation_id is None:
            conversation_id = str(uuid.uuid4())
        
        self._conversations[conversation_id] = {
            "id": conversation_id,
            "created_at": datetime.now().isoformat(),
            "messages": [],
            "system_prompt": system_prompt,
        }
        
        return conversation_id
    
    def add_message(
        self,
        conversation_id: str,
        role: str,
        content: str,
    ) -> None:
        """
        Add a message to a conversation.
        
        Args:
            conversation_id: Conversation ID
            role: Message role ("user", "assistant", "system")
            content: Message content
        
        Raises:
            KeyError: If conversation doesn't exist
        """
        if conversation_id not in self._conversations:
            raise KeyError(f"Conversation {conversation_id} not found")
        
        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat(),
        }
        
        self._conversations[conversation_id]["messages"].append(message)
    
    def get_messages(self, conversation_id: str) -> List[Dict[str, str]]:
        """
        Get all messages for a conversation in Argo API format.
        
        Args:
            conversation_id: Conversation ID
        
        Returns:
            List of message dicts with "role" and "content" keys
        
        Raises:
            KeyError: If conversation doesn't exist
        """
        if conversation_id not in self._conversations:
            raise KeyError(f"Conversation {conversation_id} not found")
        
        conv = self._conversations[conversation_id]
        messages = []
        
        # Add system prompt if present
        if conv.get("system_prompt"):
            messages.append({
                "role": "system",
                "content": conv["system_prompt"],
            })
        
        # Add conversation messages
        for msg in conv["messages"]:
            messages.append({
                "role": msg["role"],
                "content": msg["content"],
            })
        
        return messages
    
    def get_conversation_info(self, conversation_id: str) -> Dict:
        """
        Get conversation metadata.
        
        Args:
            conversation_id: Conversation ID
        
        Returns:
            Dictionary with conversation info
        
        Raises:
            KeyError: If conversation doesn't exist
        """
        if conversation_id not in self._conversations:
            raise KeyError(f"Conversation {conversation_id} not found")
        
        conv = self._conversations[conversation_id]
        return {
            "id": conv["id"],
            "created_at": conv["created_at"],
            "message_count": len(conv["messages"]),
            "system_prompt": conv.get("system_prompt"),
        }
    
    def list_conversations(self) -> List[str]:
        """
        List all conversation IDs.
        
        Returns:
            List of conversation IDs
        """
        return list(self._conversations.keys())
    
    def delete_conversation(self, conversation_id: str) -> None:
        """
        Delete a conversation.
        
        Args:
            conversation_id: Conversation ID
        
        Raises:
            KeyError: If conversation doesn't exist
        """
        if conversation_id not in self._conversations:
            raise KeyError(f"Conversation {conversation_id} not found")
        
        del self._conversations[conversation_id]
    
    def clear_history(self, conversation_id: str) -> None:
        """
        Clear message history for a conversation (keeps conversation).
        
        Args:
            conversation_id: Conversation ID
        
        Raises:
            KeyError: If conversation doesn't exist
        """
        if conversation_id not in self._conversations:
            raise KeyError(f"Conversation {conversation_id} not found")
        
        self._conversations[conversation_id]["messages"] = []


# Global conversation manager instance
_conversation_manager = ConversationManager()


def get_conversation_manager() -> ConversationManager:
    """Get the global conversation manager instance."""
    return _conversation_manager
