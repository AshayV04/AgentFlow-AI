# AgentFlow-AI 🛒🤖

**Author: Ashay Vairat**

> A full-stack AI agent that lets you manage your shopping list entirely through natural language chat — powered by LangGraph, FastAPI, MCP, and Google Gemini.

[![Watch the video](docs/langgraph-fastapi-mcp-server-demo.jpg)](docs/langgraph-fastapi-mcp-server-demo.mp4)

---

## What is AgentFlow-AI?

AgentFlow-AI turns a shopping list REST API into an **MCP (Model Context Protocol) server**, then connects a **LangGraph ReAct agent** to it. You can talk to the agent in plain English to add, remove, and manage items — plus get AI-powered extras like recipe suggestions, product lookups, and smart categorization.

```
You: "Add milk and eggs to my list"
You: "What can I cook with what I have?"
You: "Organize my list by store section"
```

---

## Architecture

```
User (Browser)
     │
     ▼
Gradio Chat UI  ──────────  http://localhost:7860
     │
     ▼
LangGraph ReAct Agent  (Google Gemini 2.0 Flash)
     │
     │  MCP tools discovered via SSE
     ▼
FastAPI + MCP Server  ──────  http://localhost:8000
     │
     ▼
SQLite Database  (shopping_list.db)
```

---

## Features

### 🛒 Shopping List Management
| What you say | What happens |
|---|---|
| "Add milk and eggs" | Creates items in your list |
| "What's in my list?" | Shows all current items |
| "I just bought the milk" | Marks milk as completed |
| "Remove tomato sauce" | Deletes the item |
| "I need 2 spaghetti packs" | Updates quantity |

### 🤖 AI-Powered Smart Tools
| What you say | Tool used | Data source |
|---|---|---|
| "Look up info about olive oil" | Price Lookup | Open Food Facts (free) |
| "What recipes can I make?" | Recipe Suggestions | Google Gemini |
| "Categorize my list by section" | Auto-Categorization | Google Gemini |

---

## Technology Stack

| Technology | Purpose |
|---|---|
| [FastAPI](https://fastapi.tiangolo.com/) | High-performance REST API backend |
| [FastAPI-MCP](https://fastapi-mcp.tadata.com/) | Auto-converts FastAPI routes into MCP tools |
| [MCP](https://www.anthropic.com/news/model-context-protocol) | Protocol for AI ↔ tool communication |
| [LangGraph](https://langgraph.dev/) | ReAct agent framework (graph-based AI) |
| [LangChain](https://langchain.com/) | LLM abstraction and tool orchestration |
| [Google Gemini 2.0 Flash](https://aistudio.google.com/) | Free LLM powering the agent and smart tools |
| [Gradio](https://gradio.app/) | Chat web interface |
| [SQLAlchemy](https://www.sqlalchemy.org/) | Async ORM for database operations |
| [SQLite](https://www.sqlite.org/) | Lightweight local database |
| [Alembic](https://alembic.sqlalchemy.org/) | Database migration management |
| [uv](https://docs.astral.sh/uv/) | Fast Python package manager |

---

## Quick Start

### Prerequisites
- Python 3.11+
- A free Google Gemini API key from [aistudio.google.com](https://aistudio.google.com/apikey)

### 1. Install `uv`

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### 2. Clone and Install Dependencies

```bash
git clone <your-repo-url>
cd langgraph-fastapi-mcp-server-demo-main
uv sync
```

### 3. Set Up Your API Key

Create a `.env` file in the project root:

```bash
# .env
GOOGLE_API_KEY=your-google-api-key-here
```

> 💡 Get a **free** Google Gemini API key (no credit card required) at [aistudio.google.com/apikey](https://aistudio.google.com/apikey)

### 4. Run the FastAPI Backend

Open **Terminal 1** and run:

```bash
uv run uvicorn server.main:app --host 0.0.0.0 --port 8000 --reload
```

✅ Verify it's running: [http://localhost:8000/docs](http://localhost:8000/docs)

### 5. Run the Chatbot

Open **Terminal 2** and run:

```bash
uv run chatbot.py
```

✅ Open the chat UI: [http://localhost:7860](http://localhost:7860)

> ⚠️ **Order matters** — always start the FastAPI server (Step 4) before the chatbot (Step 5).

---

## API Endpoints

The FastAPI server exposes these endpoints, all automatically available as MCP tools to the agent:

### Shopping Lists
| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/shopping-lists/` | Create a new shopping list |
| `GET` | `/shopping-lists/` | Get all shopping lists |
| `GET` | `/shopping-lists/{id}` | Get a list with all its items |
| `PUT` | `/shopping-lists/{id}` | Update a list |
| `DELETE` | `/shopping-lists/{id}` | Delete a list and all items |

### Shopping Items
| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/shopping-items/` | Add an item to a list |
| `GET` | `/shopping-items/` | Get all items (filterable by list) |
| `GET` | `/shopping-items/{id}` | Get a specific item |
| `PUT` | `/shopping-items/{id}` | Update an item |
| `DELETE` | `/shopping-items/{id}` | Delete an item |
| `PATCH` | `/shopping-items/{id}/toggle` | Toggle item completion status |

### Smart Tools
| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/tools/price-lookup` | Look up product info by name |
| `GET` | `/tools/recipe-suggestions` | Get AI recipe ideas from a list |
| `GET` | `/tools/categorize-list` | Categorize list by grocery section |

---

## Project Structure

```
AgentFlow-AI/
├── chatbot.py              # LangGraph ReAct agent + Gradio UI
├── pyproject.toml          # Dependencies
├── .env                    # Your API keys (gitignored)
├── .env.example            # Template for environment variables
├── shopping_list.db        # SQLite database (auto-created)
│
└── server/
    ├── main.py             # FastAPI app + MCP server setup
    ├── models.py           # SQLAlchemy ORM models
    ├── schemas.py          # Pydantic request/response schemas
    ├── crud.py             # Async database operations
    ├── database.py         # DB engine and session config
    ├── tools.py            # Smart tool logic (Gemini + Open Food Facts)
    │
    └── alembic/            # Database migrations
        ├── env.py
        └── versions/
```

---

## Example Conversations

```
You:   "I need to buy a watermelon"
Agent: "I've added watermelon to your shopping list! ✅"

You:   "What's in my shopping list?"
Agent: "Here's your current list:
        • Watermelon (1) — pending"

You:   "Add spaghetti and tomato sauce"
Agent: "Added both items to your list!"

You:   "What can I cook with my list?"
Agent: "Here are 3 recipe ideas based on your ingredients:
        1. Spaghetti Pomodoro — uses: spaghetti, tomato sauce...
        ..."

You:   "Categorize my list by grocery section"
Agent: "Here's your list organized by section:
        🥬 Produce: watermelon
        🍝 Pantry & Dry Goods: spaghetti, tomato sauce"

You:   "I just bought the watermelon"
Agent: "Marked watermelon as completed! ✅"
```

---

## License

This project is open source and available under the MIT License.
