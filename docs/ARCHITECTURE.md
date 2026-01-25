# Architecture Overview

This document describes the technical architecture of the MCP AI Tool Server Platform.

## System Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                           AI / LLM Client                                │
│                    (Claude, GPT, Custom Agent)                          │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                                    │ MCP Protocol (Streamable HTTP)
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                         Traefik Reverse Proxy                            │
│                    (TLS Termination, Load Balancing)                    │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
              ┌─────────────────────┼─────────────────────┐
              │                     │                     │
              ▼                     ▼                     ▼
┌─────────────────────┐ ┌─────────────────────┐ ┌─────────────────────┐
│    MCPO Gateway     │ │   Direct Access     │ │   Direct Access     │
│  (Aggregated MCP)   │ │   giphymcp:6700     │ │   ytmcp:6700        │
└─────────────────────┘ └─────────────────────┘ └─────────────────────┘
              │
              ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                         MCP Server Fleet                                 │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐     │
│  │  Giphy   │ │ YouTube  │ │ Wolfram  │ │  Piston  │ │   CVE    │     │
│  │   MCP    │ │   MCP    │ │   MCP    │ │   MCP    │ │   MCP    │     │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘ └──────────┘     │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐                                │
│  │  Tenor   │ │  User    │ │  Search  │                                │
│  │   MCP    │ │ Context  │ │   MCP    │                                │
│  └──────────┘ └──────────┘ └──────────┘                                │
└─────────────────────────────────────────────────────────────────────────┘
              │
              ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                        External APIs                                     │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐     │
│  │ Giphy    │ │ YouTube  │ │ Wolfram  │ │ Piston   │ │   NVD    │     │
│  │   API    │ │   API    │ │   API    │ │   API    │ │   API    │     │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘ └──────────┘     │
│  ┌──────────┐ ┌──────────┐                                             │
│  │ Tenor    │ │DuckDuck  │                                             │
│  │   API    │ │   Go     │                                             │
│  └──────────┘ └──────────┘                                             │
└─────────────────────────────────────────────────────────────────────────┘
```

## Component Overview

### MCP Server Layer

Each MCP server is a standalone Python service implementing the Model Context Protocol:

```
servers/
├── giphy/          # GIF search and retrieval
│   ├── Dockerfile
│   ├── requirements.txt
│   └── server.py
├── youtube/        # Video search and transcripts
├── wolframalpha/   # Computational queries
├── piston/         # Code execution
├── cve/            # Vulnerability database
├── tenor/          # GIF search (Tenor)
├── usercontext/    # User history and analytics
└── search/         # Web search (DuckDuckGo)
```

### FastMCP Framework

All servers use the FastMCP framework for MCP protocol handling:

```python
from fastmcp import FastMCP

mcp = FastMCP(
    name="ServiceName",
    instructions="Description of service capabilities"
)

@mcp.tool()
async def tool_name(param: Annotated[str, Field(description="...")]) -> Dict:
    """Tool description for LLM consumption"""
    # Implementation
    return result
```

### Transport Protocol

The platform uses **Streamable HTTP** transport for MCP communication:

- **Endpoint**: `/mcp` on each server
- **Port**: 6700 (standardized across all servers)
- **Format**: JSON-RPC 2.0 over HTTP POST
- **Features**: Supports streaming responses for long-running operations

## Data Flow

### Tool Discovery

```
LLM → POST /mcp (tools/list) → MCP Server → JSON Schema Response
```

### Tool Execution

```
LLM → POST /mcp (tools/call) → MCP Server → External API → Response → LLM
```

### Example Request/Response

**Request:**
```json
{
  "jsonrpc": "2.0",
  "method": "tools/call",
  "params": {
    "name": "search_youtube_videos",
    "arguments": {
      "query": "machine learning tutorial",
      "max_results": 5
    }
  },
  "id": 1
}
```

**Response:**
```json
{
  "jsonrpc": "2.0",
  "result": {
    "content": [
      {
        "type": "text",
        "text": "{\"videos\": [...]}"
      }
    ]
  },
  "id": 1
}
```

## Container Architecture

### Docker Compose Profiles

| Profile | Use Case | Features |
|---------|----------|----------|
| `docker-compose.yml` | Production | Traefik TLS, external domains |
| `docker-compose-full.yml` | Full stack | All servers + MCPO + Traefik |
| `docker-compose-mcponly.yml` | Development | Servers only, no proxy |
| `docker-compose-mcpo.yml` | Gateway mode | Individual MCPO per server |

### Container Network

```
┌─────────────────────────────────────────┐
│            Docker Network: intranet      │
│                                          │
│  ┌────────────┐    ┌────────────┐       │
│  │ giphymcp   │    │  ytmcp     │       │
│  │   :6700    │    │   :6700    │       │
│  └────────────┘    └────────────┘       │
│                                          │
│  ┌────────────┐    ┌────────────┐       │
│  │   wamcp    │    │ pistonmcp  │       │
│  │   :6700    │    │   :6700    │       │
│  └────────────┘    └────────────┘       │
│                                          │
│  ┌────────────┐    ┌────────────┐       │
│  │  cvemcp    │    │ tenormcp   │       │
│  │   :6700    │    │   :6700    │       │
│  └────────────┘    └────────────┘       │
│                                          │
│  ┌────────────┐    ┌────────────┐       │
│  │ usersmcp   │    │ searchmcp  │       │
│  │   :6700    │    │   :6700    │       │
│  └────────────┘    └────────────┘       │
│                                          │
│  ┌────────────┐                         │
│  │   mcpo     │                         │
│  │   :8000    │                         │
│  └────────────┘                         │
└─────────────────────────────────────────┘
```

## MCP Server Details

### Giphy Server

- **Tools**: `get_random_giphy_image`, `translate_to_giphy_image`, `search_giphy_gifs`, `get_trending_gifs`
- **Features**: WebP optimization, content rating filters, multiple rendition support

### YouTube Server

- **Tools**: `search_youtube_videos`, `get_video_details`, `get_video_transcript`, `get_channel_info`
- **Features**: Transcript extraction with manual/auto detection, multiple URL format support

### WolframAlpha Server

- **Tools**: `calculate_math`, `get_scientific_data`, `query_knowledge`
- **Features**: Mathematical computation, scientific data retrieval, natural language queries

### Piston Server

- **Tools**: `execute_code`, `get_piston_runtimes`, `get_available_language_versions`
- **Features**: 50+ language support, automatic version selection, stdin/args support

### CVE Server

- **Tools**: `get_recent_cves`, `get_cve_details`, `search_cves`
- **Features**: CVSS scoring, date range filtering, severity classification

### Tenor Server

- **Tools**: `search_tenor_gifs`, `get_trending_tenor_gifs`, `get_tenor_categories`
- **Features**: Content filtering, locale support, multiple format selection

### User Context Server

- **Tools**: `get_user_context`, `get_conversation_context`, `get_user_word_cloud`
- **Features**: Message history retrieval, conversation analysis, word frequency analytics

### Search Server

- **Tools**: `search_web`
- **Features**: DuckDuckGo integration, privacy-respecting search, formatted results

## Interactive Client

The interactive client (`client/interactive_client.py`) provides a console interface for testing:

```
┌────────────────────────────────────────┐
│         Interactive MCP Client          │
├────────────────────────────────────────┤
│ 1. Giphy - GIF search                  │
│ 2. YouTube - Video search              │
│ 3. WolframAlpha - Calculations         │
│ 4. Piston - Code execution             │
│ 5. CVE - Vulnerabilities               │
│ 6. Tenor - GIF search                  │
│ 7. User Context - Analytics            │
│ 8. Search - Web search                 │
└────────────────────────────────────────┘
```

Features:
- Color-coded console output
- Full JSON response display
- Default parameter values for testing
- Environment variable configuration

## Security Considerations

- API keys stored in environment variables, not in code
- Traefik provides TLS termination
- Internal Docker network isolation
- Content filtering on media APIs
- Rate limiting via external API providers
