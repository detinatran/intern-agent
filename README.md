# 🐍 GenAI Agents Infrastructure (Intern Agent)

This repository provides a complete, containerized infrastructure for building, running, and managing **GenAI agents**. It is designed for local development and experimentation, with support for multiple agent protocols and extensible components.

---

## ✨ Features

* Modular, Docker-based architecture
* Web-based UI for managing agents
* CLI for user and agent management
* Support for multiple agent protocols (GenAI, MCP, A2A)
* Built-in PostgreSQL, Redis, and Celery
* Extensible backend and router services

---

## 🧩 Architecture Overview

The system includes the following components:

* **Frontend** – Web UI for users and agent management
* **Backend** – Core API and orchestration logic
* **Router** – WebSocket-based message routing
* **Master Agents** – Coordination and control agents
* **PostgreSQL** – Persistent data storage
* **Redis** – Caching and message brokering
* **Celery** – Background task processing
* **CLI** – Command-line interface for automation and management

---

## 📎 Repository

👉 [https://github.com/genai-works-org/genai-agentos](https://github.com/genai-works-org/genai-agentos)

---

## 📚 Documentation

Each major component has its own README:

* [CLI](cli/README.md)
* [Backend](backend/README.md)
* [Master Agents](master-agent/README.md)
* [Router](router/README.md)
* [Frontend](frontend/README.md)

---

## 🧠 Supported Agent Types

| Agent Type       | Description                                        |
| ---------------- | -------------------------------------------------- |
| **GenAI Agents** | Integrated via the `genai-protocol` Python library |
| **MCP Servers**  | Model Context Protocol servers added via URL       |
| **A2A Servers**  | Agent-to-Agent protocol servers added via URL      |

---

## 📦 Prerequisites

Ensure the following tools are installed:

* Docker
* Docker Compose
* `make` (optional)

### Installing `make`

* **macOS**: `brew install make`
* **Linux**: `sudo apt-get install make`

---

## 🚀 Local Setup

### 1. Clone the repository

```bash
git clone https://github.com/genai-works-org/genai-agentos.git
cd genai-agentos
```

### 2. Create environment configuration

```bash
cp .env-example .env
```

* A `.env` file **must exist** for the platform to start.
* All variables in `.env-example` are commented out.
* Uncomment and customize variables as needed.

### 3. Start Docker

Make sure Docker Desktop (or Docker daemon) is running.

### 4. Start the infrastructure

```bash
make up
# or
docker compose up
```

### 5. Access services

* **Frontend UI**: [http://localhost:3000/](http://localhost:3000/)
* **Swagger API Docs**: [http://localhost:8000/docs#/](http://localhost:8000/docs#/)

---

## 👾 Supported Providers and Models

* **OpenAI**: `gpt-4o`

---

## 🌐 Ngrok Setup (Optional)

Use Ngrok to expose local WebSocket endpoints.

### Install Ngrok

* **macOS**: `brew install ngrok/ngrok/ngrok`
* **Linux**: `sudo snap install ngrok`

### Authenticate

```bash
ngrok config add-authtoken <YOUR_AUTH_TOKEN>
```

### Start tunnel

```bash
ngrok http 8080
```

Update the generated WebSocket URL in:

```
genai_session.session.GenAISession
```

---

## 🤖 Agent Registration (Quick Start)

> For full details, see [CLI README](cli/README.md)

```bash
cd cli/

# Register a new user
python cli.py signup -u <username>

# Login and obtain JWT token
python cli.py login -u <username> -p <password>

# Register an agent
python cli.py register_agent \
  --name <agent_name> \
  --description <agent_description>

cd agents/

# Run the agent
uv run python <agent_name>.py
# or
python <agent_name>.py
```

---

## 💎 Environment Variables

| Variable                    | Description             | Default / Example           |
| --------------------------- | ----------------------- | --------------------------- |
| `FRONTEND_PORT`             | Frontend port           | `3000`                      |
| `ROUTER_WS_URL`             | Router WebSocket URL    | `ws://genai-router:8080/ws` |
| `SECRET_KEY`                | JWT & encryption secret | `openssl rand -hex 32`      |
| `POSTGRES_HOST`             | PostgreSQL host         | `genai-postgres`            |
| `POSTGRES_USER`             | PostgreSQL user         | `postgres`                  |
| `POSTGRES_PASSWORD`         | PostgreSQL password     | `postgres`                  |
| `POSTGRES_DB`               | PostgreSQL DB name      | `postgres`                  |
| `POSTGRES_PORT`             | PostgreSQL port         | `5432`                      |
| `DEBUG`                     | Enable debug logging    | `True / False`              |
| `MASTER_AGENT_API_KEY`      | Master Agent API key    | internal                    |
| `MASTER_BE_API_KEY`         | Master Backend API key  | internal                    |
| `BACKEND_CORS_ORIGINS`      | Allowed CORS origins    | `["*"]`                     |
| `DEFAULT_FILES_FOLDER_NAME` | File storage path       | `/files`                    |
| `CLI_BACKEND_ORIGIN_URL`    | Backend URL for CLI     | `http://localhost:8000`     |

---

## 🛠️ Troubleshooting

### MCP or A2A server not reachable

If your server runs locally, replace `localhost` with:

```
http://host.docker.internal:<port>
```

Examples:

* MCP: `http://host.docker.internal:8000/mcp`
* A2A: `http://host.docker.internal:10002`

> Do **not** append `/.well-known/agent.json` for A2A servers.

---

### MCP server still inaccessible

* Ensure `streamable-http` protocol support
* Confirm the server is remotely accessible

⚠️ Notes:

* `sse` protocol is deprecated
* `stdio` is not yet supported

---

### Docker issues

If you encounter persistent Docker errors:

1. Stop and remove all containers
2. Remove images
3. Remove volumes (**data will be deleted**)
4. Prune unused Docker objects

This typically resolves environment-related issues.

---

## 📄 License

This project is licensed under the **MIT License**. See [LICENSE](LICENSE) for details.
