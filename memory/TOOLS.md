# TOOLS.md — Available Tools

Reference for the tools available to the system. Read before choosing an approach for any task.

## MCP Servers (configure in `.mcp.json`)

OpenClaude is provider-agnostic. Wire up whichever MCP servers you use via `.mcp.json` (see `.mcp.example.json`) and reference their credentials through `.env`. Common categories:

- **Code / repos** — a GitHub (or similar) MCP server for repos, issues, PRs and code search.
- **Web search** — a search/scraping MCP server for web search and content extraction.
- **Database** — a Postgres/Supabase-style MCP server for structured data and vector storage.
- **Messaging** — a chat MCP server for proactive notifications to the user.
- **Deploy** — a hosting/deploy MCP server for shipping sites.
- **Docs / drive** — a document store MCP server for files.
- **Design / UI** — design and UI-generation MCP servers.
- **Filesystem** — scoped filesystem access to allowed paths.

Each server's credentials come from environment variables — never hardcode tokens.

## Native Claude Code tools

| Tool | Use |
|------|-----|
| `Read` | Read project files |
| `Write` | Create new files |
| `Edit` | Modify existing files |
| `Bash` | Run shell commands |
| `Grep` | Search inside files |
| `Glob` | List files by pattern |
| `WebSearch` | Quick web search |
| `WebFetch` | Fetch a specific URL |
| `Agent` | Launch a specialized subagent |

## Selection rule

1. Task with a clear owner → delegate to the agent
2. Business / CRM data → CRM MCP server
3. Web / deploy → deploy MCP server
4. Web search → search MCP server, native `WebSearch` as fallback
5. Structured data / vector search → database MCP server
6. Communication with the user → messaging MCP server
7. Project files → native tools (Read/Write/Edit)

## Golden rule

Before doing something manually → check whether an MCP server does it better.
