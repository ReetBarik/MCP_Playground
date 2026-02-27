"""Argo Gateway API client for LLM interactions."""

import os
import requests
from typing import List, Dict, Optional, Any, Union
from enum import Enum


class ArgoEnvironment(Enum):
    """Argo API environment options."""
    PROD = "prod"
    DEV = "dev"
    TEST = "test"


class ArgoClient:
    """Client for interacting with Argo Gateway API."""
    
    # Base URLs for different environments
    BASE_URLS = {
        ArgoEnvironment.PROD: "https://apps.inside.anl.gov/argoapi/api/v1/resource",
        ArgoEnvironment.DEV: "https://appsdev.inside.anl.gov/argoapi/api/v1/resource",
        ArgoEnvironment.TEST: "https://appstest.inside.anl.gov/argoapi/api/v1/resource",
    }
    
    def __init__(self, environment: ArgoEnvironment = ArgoEnvironment.PROD):
        """
        Initialize Argo client.
        
        Args:
            environment: Argo environment to use (prod, dev, or test)
        """
        self.environment = environment
        self.base_url = self.BASE_URLS[environment]
        self.username = os.getenv("ARGO_USERNAME")
        
        if not self.username:
            raise ValueError("ARGO_USERNAME environment variable not set")
        
        # Detect if using proxy (OpenAI-compatible endpoint)
        http_proxy = os.getenv("HTTP_PROXY", "") or os.getenv("HTTPS_PROXY", "")
        self.use_openai_format = "localhost" in http_proxy.lower() or "127.0.0.1" in http_proxy.lower()
    
    def chat_completion(
        self,
        model: str,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None,
        top_p: Optional[float] = None,
        max_tokens: Optional[int] = None,
        stop: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """
        Call Argo Gateway API chat completion endpoint.
        
        Args:
            model: Model name (e.g., "gpt4o", "claudesonnet46", "gemini25pro")
            messages: List of message dicts with "role" and "content" keys
            temperature: Sampling temperature (0-2)
            top_p: Nucleus sampling parameter
            max_tokens: Maximum tokens to generate
            stop: List of stop sequences
        
        Returns:
            API response dictionary
        
        Raises:
            requests.RequestException: If API call fails
        """
        # Use OpenAI-compatible endpoint if using proxy, otherwise use Argo-specific endpoint
        if self.use_openai_format:
            # Proxy provides OpenAI-compatible interface
            proxy_url = os.getenv('HTTP_PROXY', os.getenv('HTTPS_PROXY', 'http://localhost:8082'))
            url = f"{proxy_url}/v1/chat/completions"
        else:
            # Direct Argo API endpoint
            url = f"{self.base_url}/chat/"
        
        payload = {
            "model": model,
            "messages": messages,
            "user": self.username,
        }
        
        # Add optional parameters
        if temperature is not None:
            payload["temperature"] = temperature
        if top_p is not None:
            payload["top_p"] = top_p
        if max_tokens is not None:
            payload["max_tokens"] = max_tokens
        if stop is not None:
            payload["stop"] = stop if isinstance(stop, list) else [stop]
        
        response = requests.post(url, json=payload, timeout=60)
        response.raise_for_status()
        return response.json()
    
    def get_chat_response_text(self, response: Dict[str, Any]) -> str:
        """
        Extract text content from chat completion response.
        
        Args:
            response: Response dictionary from chat_completion()
        
        Returns:
            Text content of the response
        """
        try:
            # Argo API response format
            if "choices" in response and len(response["choices"]) > 0:
                return response["choices"][0]["message"]["content"]
            elif "content" in response:
                return response["content"]
            else:
                return str(response)
        except (KeyError, IndexError) as e:
            raise ValueError(f"Unexpected response format: {response}") from e
    
    def embedding(
        self,
        input_text: Union[str, List[str]],
        model: str = "ada002",
    ) -> Dict[str, Any]:
        """
        Call Argo Gateway API embedding endpoint.
        
        Args:
            input_text: Single string or list of strings to embed
            model: Embedding model name (ada002, v3large, v3small)
        
        Returns:
            API response dictionary with embeddings
        
        Raises:
            requests.RequestException: If API call fails
        """
        # Use OpenAI-compatible endpoint if using proxy, otherwise use Argo-specific endpoint
        if self.use_openai_format:
            # Proxy provides OpenAI-compatible interface
            proxy_url = os.getenv('HTTP_PROXY', os.getenv('HTTPS_PROXY', 'http://localhost:8082'))
            url = f"{proxy_url}/v1/embeddings"
        else:
            # Direct Argo API endpoint
            url = f"{self.base_url}/embed/"
        
        payload = {
            "model": model,
            "input": input_text,
            "user": self.username,
        }
        
        response = requests.post(url, json=payload, timeout=60)
        response.raise_for_status()
        return response.json()
    
    def get_embedding_vector(self, response: Dict[str, Any], index: int = 0) -> List[float]:
        """
        Extract embedding vector from embedding response.
        
        Args:
            response: Response dictionary from embedding()
            index: Index of the embedding to extract (if multiple inputs)
        
        Returns:
            List of floats representing the embedding vector
        """
        try:
            if "data" in response and len(response["data"]) > index:
                return response["data"][index]["embedding"]
            elif "embedding" in response:
                return response["embedding"]
            else:
                raise ValueError(f"Unexpected response format: {response}")
        except (KeyError, IndexError) as e:
            raise ValueError(f"Unexpected response format: {response}") from e


# Convenience function to get a default client instance
def get_argo_client(environment: Optional[str] = None) -> ArgoClient:
    """
    Get an Argo client instance.
    
    Args:
        environment: Environment name ("prod", "dev", "test") or None for default (prod)
    
    Returns:
        ArgoClient instance
    """
    if environment:
        env = ArgoEnvironment(environment.lower())
    else:
        # Default to prod, but check for ARGO_ENV env var
        env_str = os.getenv("ARGO_ENV", "prod").lower()
        env = ArgoEnvironment(env_str)
    
    return ArgoClient(env)
