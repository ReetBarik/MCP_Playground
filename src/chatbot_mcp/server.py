"""Main MCP server implementation for the chatbot."""

from fastmcp import FastMCP
import os
import re
import requests
import tempfile
from typing import Optional, Tuple
from pypdf import PdfReader
import arxiv
from .argo_client import get_argo_client
from .tools import register_tools

# Create the MCP server
mcp = FastMCP("Chatbot MCP Server")

# Initialize Argo client and register chatbot tools
try:
    argo_client = get_argo_client()
    register_tools(mcp, argo_client)
except ValueError as e:
    # Argo client initialization failed (e.g., missing ARGO_USERNAME)
    # Server will still run but chatbot tools won't be available
    print(f"Warning: Argo client not initialized: {e}")
    argo_client = None


def parse_arxiv_id(url_or_doi: str) -> Optional[str]:
    """
    Extract arXiv ID from various formats.
    
    Supports:
    - arXiv:1706.03762
    - https://arxiv.org/abs/1706.03762
    - https://arxiv.org/pdf/1706.03762.pdf
    - arxiv.org/abs/1706.03762
    - 1706.03762 (bare arXiv ID)
    
    Returns:
        arXiv ID (e.g., "1706.03762") or None if not an arXiv link
    """
    # Pattern for arXiv ID: YYMM.NNNNN or YYMM.NNNNNvN
    arxiv_id_pattern = r'(\d{4}\.\d{4,5}(?:v\d+)?)'
    
    # Check for arXiv: prefix
    if url_or_doi.startswith('arXiv:') or url_or_doi.startswith('arxiv:'):
        match = re.search(arxiv_id_pattern, url_or_doi)
        if match:
            return match.group(1)
    
    # Check for arxiv.org URLs
    if 'arxiv.org' in url_or_doi.lower():
        match = re.search(arxiv_id_pattern, url_or_doi)
        if match:
            return match.group(1)
    
    # Check if the entire string is just an arXiv ID (bare format)
    # Strip whitespace and check if it matches the pattern exactly
    stripped = url_or_doi.strip()
    if re.fullmatch(arxiv_id_pattern, stripped):
        return stripped
    
    return None


def detect_paper_type(url_or_doi: str) -> Tuple[str, Optional[str]]:
    """
    Detect if input is arXiv, PDF URL, or other URL.
    
    Returns:
        Tuple of (type, identifier)
        - type: "arxiv", "pdf", or "url"
        - identifier: arXiv ID, PDF URL, or original URL
    """
    arxiv_id = parse_arxiv_id(url_or_doi)
    if arxiv_id:
        return ("arxiv", arxiv_id)
    
    # Check if it's a PDF URL
    if url_or_doi.lower().endswith('.pdf') or 'pdf' in url_or_doi.lower():
        return ("pdf", url_or_doi)
    
    # Default to generic URL
    return ("url", url_or_doi)


def fetch_arxiv_paper(arxiv_id: str) -> Optional[str]:
    """
    Fetch paper text from arXiv using the arxiv library.
    
    Args:
        arxiv_id: arXiv ID (e.g., "1706.03762")
    
    Returns:
        Extracted text from the paper, or None if failed
    """
    try:
        # Temporarily disable proxy for arXiv API calls
        # (arXiv should be accessed directly, not through Argo proxy)
        old_http_proxy = os.environ.pop('HTTP_PROXY', None)
        old_https_proxy = os.environ.pop('HTTPS_PROXY', None)
        
        try:
            # Search for the paper
            search = arxiv.Search(id_list=[arxiv_id])
            paper = next(search.results(), None)
            
            if not paper:
                return None
            
            # Download PDF
            pdf_path = paper.download_pdf(dirpath=tempfile.gettempdir())
        finally:
            # Restore proxy settings
            if old_http_proxy:
                os.environ['HTTP_PROXY'] = old_http_proxy
            if old_https_proxy:
                os.environ['HTTPS_PROXY'] = old_https_proxy
        
        # Extract text from PDF
        reader = PdfReader(pdf_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        
        # Clean up
        os.remove(pdf_path)
        
        return text
    except Exception as e:
        return f"Error fetching arXiv paper: {str(e)}"


def fetch_pdf_from_url(url: str) -> Optional[str]:
    """
    Download PDF from URL and extract text.
    
    Args:
        url: URL to PDF file
    
    Returns:
        Extracted text from PDF, or error message if failed
    """
    try:
        # Download PDF (don't use proxy for external URLs)
        response = requests.get(url, timeout=30, proxies={'http': None, 'https': None})
        response.raise_for_status()
        
        # Save to temp file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
            tmp_file.write(response.content)
            tmp_path = tmp_file.name
        
        # Extract text
        reader = PdfReader(tmp_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        
        # Clean up
        os.remove(tmp_path)
        
        return text
    except Exception as e:
        return f"Error fetching PDF: {str(e)}"

# Add a simple test tool
@mcp.tool()
def echo(message: str) -> str:
    """Echo back a message. Useful for testing."""
    return f"Echo: {message}"

@mcp.tool()
def summarize_paper(
    url_or_doi: str,
    model: str = "gpt4o",
    max_tokens: Optional[int] = 2000,
) -> str:
    """
    Fetch a research paper from a URL or arXiv DOI and summarize it using Argo LLM.
    
    Args:
        url_or_doi: URL to a paper (PDF or webpage) or arXiv DOI/URL
        model: LLM model to use for summarization (default: "gpt4o")
        max_tokens: Maximum tokens for the summary (default: 2000)
    
    Returns:
        Summary of the paper
    """
    if argo_client is None:
        return "Error: Argo client not available. Please set ARGO_USERNAME environment variable."
    
    # Step 1: Detect paper type
    paper_type, identifier = detect_paper_type(url_or_doi)
    
    # Step 2: Fetch paper content
    text = None
    if paper_type == "arxiv":
        text = fetch_arxiv_paper(identifier)
        if not text or text.startswith("Error"):
            return f"Failed to fetch arXiv paper {identifier}: {text}"
    elif paper_type == "pdf":
        text = fetch_pdf_from_url(identifier)
        if not text or text.startswith("Error"):
            return f"Failed to fetch PDF: {text}"
    else:
        return f"URL fetching not yet implemented for: {identifier}"
    
    if not text:
        return "Error: Failed to extract text from paper"
    
    # Step 3: Truncate text if too long (to fit within token limits)
    # Most models have context limits, so we'll take first ~100k characters
    max_chars = 100000
    if len(text) > max_chars:
        text = text[:max_chars] + "\n\n[Text truncated due to length...]"
    
    # Step 4: Use Argo API to summarize
    summarization_prompt = f"""Please provide a comprehensive summary of the following research paper. Include:
1. Main research question or objective
2. Key methodology or approach
3. Main findings or results
4. Conclusions or implications

Paper text:
{text}"""
    
    try:
        messages = [
            {
                "role": "system",
                "content": "You are a helpful assistant that summarizes research papers clearly and concisely.",
            },
            {
                "role": "user",
                "content": summarization_prompt,
            },
        ]
        
        response = argo_client.chat_completion(
            model=model,
            messages=messages,
            max_tokens=max_tokens,
            temperature=0.3,  # Lower temperature for more focused summaries
        )
        
        summary = argo_client.get_chat_response_text(response)
        return summary
        
    except Exception as e:
        return f"Error generating summary with Argo API: {str(e)}"

def main():
    """Entry point for the MCP server."""
    # Run the server (this blocks, waiting for JSON-RPC messages via stdio)
    mcp.run()

if __name__ == "__main__":
    main()
