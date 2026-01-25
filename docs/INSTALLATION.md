# Installation Guide

This guide covers the installation and deployment of the MCP AI Tool Server Platform.

## Prerequisites

### Required Software

- **Docker** (version 20.10 or higher)
- **Docker Compose** (version 2.0 or higher)
- **Git** for cloning the repository

### Optional Software

- **Python 3.11+** (only if running servers locally without Docker)
- **pip** or **uv** for Python package management

### API Keys Required

You will need to obtain API keys from the following services:

| Service | Purpose | Registration URL |
|---------|---------|-----------------|
| Giphy | GIF search and retrieval | https://developers.giphy.com/ |
| YouTube | Video search and transcripts | https://console.developers.google.com/ |
| WolframAlpha | Computational queries | https://developer.wolframalpha.com/ |
| Tenor | GIF search engine | https://developers.google.com/tenor/guides/quickstart |
| NVD (optional) | CVE lookups with higher rate limits | https://nvd.nist.gov/developers/request-an-api-key |

## Installation Steps

### 1. Clone the Repository

```bash
git clone <repository-url>
cd mcp
```

### 2. Configure Environment Variables

Copy the environment template and add your API keys:

```bash
cp .env.template .env
```

Edit `.env` with your preferred editor and fill in your API keys.

### 3. Choose a Deployment Configuration

The platform provides multiple Docker Compose configurations:

| Configuration | File | Description |
|--------------|------|-------------|
| Production | `docker-compose.yml` | Full production setup with Traefik TLS |
| Full Stack | `docker-compose-full.yml` | All servers with MCPO proxy and Traefik |
| MCP Only | `docker-compose-mcponly.yml` | Servers without reverse proxy |
| MCPO Mode | `docker-compose-mcpo.yml` | Individual MCPO proxies per server |

### 4. Build and Start Services

For production deployment with Traefik:

```bash
docker compose up -d --build
```

For development without external proxy:

```bash
docker compose -f docker-compose-mcponly.yml up -d --build
```

### 5. Verify Deployment

Check that all containers are running:

```bash
docker compose ps
```

Test a server endpoint:

```bash
curl -X POST http://localhost:6700/mcp \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc": "2.0", "method": "tools/list", "id": 1}'
```

## Quick Start with Interactive Client

The interactive client provides a convenient way to test all MCP servers:

### Using Docker (Recommended)

```bash
cd client
./start.sh
```

To rebuild the client container:

```bash
./start.sh --rebuild
```

### Using Python Locally

```bash
cd client
pip install -r requirements.txt
python interactive_client.py
```

## Network Configuration

### Docker Network

All services communicate over the `intranet` Docker network. Create it if it doesn't exist:

```bash
docker network create intranet
```

### Default Ports

| Service | Internal Port | Description |
|---------|--------------|-------------|
| All MCP Servers | 6700 | Streamable HTTP MCP endpoint |
| MCPO Proxy | 8000 | Aggregated MCP gateway |

### External Access (Production)

With Traefik configured, servers are accessible via HTTPS:

- `https://giphymcp.yourdomain.com/mcp`
- `https://ytmcp.yourdomain.com/mcp`
- `https://wamcp.yourdomain.com/mcp`
- etc.

## Updating

To update to the latest version:

```bash
git pull
docker compose down
docker compose up -d --build
```

## Uninstallation

To remove all containers and images:

```bash
docker compose down --rmi all --volumes
```
