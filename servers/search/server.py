import logging
import os
import asyncio
from typing import Annotated, Optional
from dotenv import load_dotenv
from fastmcp import FastMCP
from ddgs import DDGS

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("search-mcp-server")

# Initialize FastMCP
mcp = FastMCP(
    name="Search",
    instructions="A lightweight MCP server that provides web search capabilities using DuckDuckGo."
)

def _perform_search(query: str, max_results: int):
    """Synchronous helper for search"""
    return DDGS().text(query, max_results=max_results)

@mcp.tool()
async def search_web(
    query: Annotated[str, "The search query"],
    max_results: Annotated[int, "Number of results to return (default to 5, max 10)"] = 5
) -> str:
    """
    Perform a web search using DuckDuckGo and return formatted results.
    """
    logger.info(f"Searching for: {query} with max_results: {max_results}")
    
    if max_results > 10:
        max_results = 10
    if max_results < 1:
        max_results = 1
        
    try:
        # Run synchronous search in a thread to avoid blocking the event loop
        results = await asyncio.to_thread(_perform_search, query, max_results)
        
        if not results:
            return "No results found."
            
        formatted_results = []
        for i, result in enumerate(results, 1):
            title = result.get('title', 'No Title')
            href = result.get('href', '#')
            body = result.get('body', 'No description available.')
            
            formatted_results.append(f"{i}. [{title}]({href})\n   {body}")
            
        return "\n".join(formatted_results)
        
    except Exception as e:
        logger.error(f"Search failed: {e}")
        return f"Error performing search: {str(e)}"

if __name__ == "__main__":
    port = int(os.getenv("SEARCH_MCP_SERVER_PORT", 6700))
    logger.info(f"Starting Search MCP Server on port {port}")
    mcp.run(transport="streamable-http", host="0.0.0.0", port=port, log_level="info")
