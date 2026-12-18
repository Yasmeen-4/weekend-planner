# Weekend Planner

A small full-stack weekend planning app built with **Python, Flask, SQLAlchemy, MySQL and MCP (Model Context Protocol)**.

## Features

- Add, complete and delete tasks.
- Schedule a task by date and optional start time.
- Set category, priority and estimated duration.
- View weekly task totals and planned hours.
- Generate a balanced starter weekend plan.
- MCP server exposes tools for listing, creating and completing tasks and viewing a weekend summary.
- SQLite is available for a quick local run; MySQL is supported through `DATABASE_URL`.

## Project structure

```text
weekend-planner/
├── app.py                 # Flask web application and routes
├── config.py              # Environment-based configuration
├── database.py            # SQLAlchemy extension
├── models.py              # Task database model
├── planner_service.py     # Weekend plan and summary logic
├── mcp_server.py          # MCP tools
├── templates/index.html   # Web interface
├── static/style.css       # Styling
├── tests/test_planner.py  # Unit tests
├── .env.example           # Environment template
├── requirements.txt
└── README.md
```

## 1. Requirements

- Python 3.10+
- MySQL 8+ (optional for local testing; SQLite works without MySQL)
- Git

## 2. Set up the project

```bash
python -m venv .venv
```

Activate it:

**Windows**
```bash
.venv\Scripts\activate
```

**macOS/Linux**
```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Copy `.env.example` to `.env`. For the fastest first run, leave `DATABASE_URL` unset to use SQLite.

## 3. Use MySQL

Create a database and a dedicated user in MySQL:

```sql
CREATE DATABASE weekend_planner CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'planner_user'@'localhost' IDENTIFIED BY 'change_this_password';
GRANT ALL PRIVILEGES ON weekend_planner.* TO 'planner_user'@'localhost';
FLUSH PRIVILEGES;
```

Then set `DATABASE_URL` in `.env`:

```text
DATABASE_URL=mysql+pymysql://planner_user:change_this_password@localhost:3306/weekend_planner?charset=utf8mb4
```

The app creates the `tasks` table on startup for this starter project. For a production deployment, add Flask-Migrate/Alembic migrations and use a secrets manager for credentials.

## 4. Run the web app

```bash
python app.py
```

Open http://127.0.0.1:5000 in your browser.

## 5. Run the MCP server

The MCP server connects to the same database configured by `DATABASE_URL`.

```bash
python mcp_server.py
```

This starts the MCP server using the SDK's default stdio transport. Configure an MCP-compatible client to launch this command from the project directory, with the same Python environment and environment variables.

Example MCP client configuration (adjust the absolute path to your own machine):

```json
{
  "mcpServers": {
    "weekend-planner": {
      "command": "/absolute/path/to/weekend-planner/.venv/bin/python",
      "args": ["/absolute/path/to/weekend-planner/mcp_server.py"]
    }
  }
}
```

On Windows, use the full path to `.venv\\Scripts\\python.exe`.

### MCP tools

| Tool | Purpose |
|---|---|
| `list_tasks` | List tasks, optionally filtered by ISO date range |
| `create_task` | Add a task with date, priority, category and duration |
| `complete_task` | Mark a task complete by ID |
| `weekend_summary` | Summarize the current Saturday and Sunday |

MCP is the integration layer: an MCP-compatible AI client can call these tools. This repository does not include a paid AI API key or assume a specific AI provider.

## 6. Run tests

```bash
pytest -q
```

## 7. Upload to GitHub

Create a new empty repository on GitHub, then run:

```bash
git init
git add .
git commit -m "Initial Weekend Planner project"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
git push -u origin main
```

Do **not** commit your `.env` file, database credentials, or API keys.

## Troubleshooting

- **MySQL connection error:** confirm MySQL is running, the database/user exist, and `DATABASE_URL` is correct.
- **MCP module missing:** activate the project virtual environment and run `pip install -r requirements.txt`.
- **MCP client cannot launch:** use absolute paths for the Python executable and `mcp_server.py`; ensure the client's working environment has the same `.env` settings.
- **Port 5000 busy:** change the port in the `app.run(...)` line in `app.py`.

## Next improvements

- User accounts and private task lists.
- Calendar sync and reminders.
- Optional LLM-powered natural-language planning.
- Recurring tasks and drag-and-drop scheduling.
- Deployment with HTTPS, managed MySQL and database migrations.
