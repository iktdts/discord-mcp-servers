# Configuration Reference

This document describes all configuration options for the MCP AI Tool Server Platform.

## Environment Variables

### Core API Keys

These API keys are required for the corresponding MCP servers to function:

```bash
# Giphy API Key (required for Giphy server)
GIPHY_API_KEY=your_giphy_api_key_here

# YouTube Data API v3 Key (required for YouTube server)
YOUTUBE_API_KEY=your_youtube_api_key_here

# WolframAlpha App ID (required for WolframAlpha server)
WOLFRAMALPHA_APP_ID=your_wolframalpha_app_id_here

# Tenor API Key (required for Tenor server)
TENOR_API_KEY=your_tenor_api_key_here

# NVD API Key (optional - increases rate limits for CVE server)
NVD_API_KEY=your_nvd_api_key_here
```

### Server Configuration

#### Logging

```bash
# Log level for all servers
# Valid values: DEBUG, INFO, WARNING, ERROR
LOG_LEVEL=INFO
```

#### Port Configuration

All MCP servers are standardized to port 6700 internally:

```bash
GIPHY_MCP_SERVER_PORT=6700
YOUTUBE_MCP_SERVER_PORT=6700
WOLFRAMALPHA_MCP_SERVER_PORT=6700
PISTON_MCP_PORT=6700
CVE_MCP_PORT=6700
TENOR_MCP_SERVER_PORT=6700
USER_MCP_PORT=6700
SEARCH_MCP_SERVER_PORT=6700
```

### Service-Specific Settings

#### Giphy Server

```bash
# Content rating filter
# Valid values: g, pg, pg-13, r
GIPHY_TRENDING_RATING=pg
```

#### Tenor Server

```bash
# Content safety filter
# Valid values: off, low, medium, high
TENOR_CONTENT_FILTER=medium

# Locale for search results
TENOR_LOCALE=en_US

# Client key for API requests
TENOR_CLIENT_KEY=mcp_tenor_server
```

#### Piston Server

```bash
# Piston API endpoint
PISTON_API_BASE_URL=https://emkc.org/api/v2/piston
```

#### User Context Server

```bash
# User API backend URL
USER_API_BASE_URL=http://usercontext_api:9000/api/v1
```

## MCPO Configuration

The MCPO (MCP-over-HTTP proxy) aggregates all MCP servers into a single endpoint. Configuration is stored in `mcpo-config.json`:

```json
{
  "mcpServers": {
    "giphy": {
      "type": "streamable-http",
      "url": "http://giphymcp:6700/mcp"
    },
    "youtube": {
      "type": "streamable-http",
      "url": "http://ytmcp:6700/mcp"
    },
    "wolframalpha": {
      "type": "streamable-http",
      "url": "http://wamcp:6700/mcp"
    },
    "piston": {
      "type": "streamable-http",
      "url": "http://pistonmcp:6700/mcp"
    },
    "cve": {
      "type": "streamable-http",
      "url": "http://cvemcp:6700/mcp"
    },
    "tenor": {
      "type": "streamable-http",
      "url": "http://tenormcp:6700/mcp"
    },
    "usercontext": {
      "type": "streamable-http",
      "url": "http://usersmcp:6700/mcp"
    },
    "search": {
      "type": "streamable-http",
      "url": "http://searchmcp:6700/mcp"
    }
  }
}
```

## Interactive Client Configuration

The interactive client reads server URLs from the `client/.env` file:

### Production HTTPS URLs (Default)

```bash
MCP_GIPHY_URL=https://giphymcp.iktdts.com/mcp
MCP_YOUTUBE_URL=https://ytmcp.iktdts.com/mcp
MCP_WOLFRAMALPHA_URL=https://wamcp.iktdts.com/mcp
MCP_PISTON_URL=https://pistonmcp.iktdts.com/mcp
MCP_CVE_URL=https://cvemcp.iktdts.com/mcp
MCP_TENOR_URL=https://tenormcp.iktdts.com/mcp
MCP_USERCONTEXT_URL=https://usersmcp.iktdts.com/mcp
MCP_SEARCH_URL=https://searchmcp.iktdts.com/mcp
```

### Local Docker Development URLs

For local development, use internal Docker network hostnames:

```bash
MCP_GIPHY_URL=http://giphymcp:6700/mcp
MCP_YOUTUBE_URL=http://ytmcp:6700/mcp
MCP_WOLFRAMALPHA_URL=http://wamcp:6700/mcp
MCP_PISTON_URL=http://pistonmcp:6700/mcp
MCP_CVE_URL=http://cvemcp:6700/mcp
MCP_TENOR_URL=http://tenormcp:6700/mcp
MCP_USERCONTEXT_URL=http://usersmcp:6700/mcp
MCP_SEARCH_URL=http://searchmcp:6700/mcp
```

## Traefik Configuration

Each service includes Traefik labels for automatic reverse proxy configuration:

```yaml
labels:
  - "traefik.enable=true"
  - "traefik.http.routers.servicename.rule=Host(`servicename.yourdomain.com`)"
  - "traefik.http.routers.servicename.entrypoints=websecure"
  - "traefik.http.routers.servicename.tls=true"
  - "traefik.http.routers.servicename.tls.certresolver=cloudflare"
  - "traefik.http.services.servicename.loadbalancer.server.port=6700"
  - "traefik.docker.network=intranet"
```

### Customizing Domain Names

Replace domain names in the Docker Compose files:

```yaml
# Change this:
- "traefik.http.routers.giphymcp.rule=Host(`giphymcp.iktdts.com`)"

# To your domain:
- "traefik.http.routers.giphymcp.rule=Host(`giphymcp.yourdomain.com`)"
```

## Docker Network Configuration

All services use the external `intranet` network:

```yaml
networks:
  intranet:
    external: true
```

Create the network before starting services:

```bash
docker network create intranet
```
