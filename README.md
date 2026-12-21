# AccessAIble-Backend

## Documentation

[API](docs/API.md)

AccessAIble-Backend is the FastAPI server for AccessAIble. It exposes `GET /health`, demo auth routes, and the draft task routes the frontend uses: create a task, read a task, cancel, and load that task's report. Login accepts one hardcoded demo account and returns a token. There is no user store. CORS allows `http://localhost:5173` and `http://127.0.0.1:5173`.

A created task is stored under `data/tasks/{taskId}/` and stays `queued`. There is no worker yet, so a task does not open a browser or write a report.

## Demo login

This prototype has no real login system. The auth routes exist so the demo can show login, a bearer token, and guest versus account task creation. There is no user store and no external auth service. `POST /auth/signup` always fails and creates no account.

Developers can sign in with this hardcoded account:

| Field | Value |
| --- | --- |
| Email | `demo@accessaible.test` |
| Password | `demo` |

A missing token creates a guest task. A valid token creates an account task, which may include a custom workflow. The hardcoded pair lives in `app/auth.py`.

## Repository structure

```text
AccessAIble-Backend/
├── app/
│   ├── main.py                  FastAPI app, CORS, and GET /health
│   ├── auth.py                  Demo login, sign-up, session, and token checks
│   ├── task_store.py            Task folders and JSON files under data/tasks/
│   ├── tasks.py                 Task routes
│   └── reports.py               Report and report-image routes
├── data/
│   └── tasks/                   One folder per task, created at runtime
├── docs/
│   └── API.md                   Routes, status codes, and response bodies
├── pyproject.toml               Python project and dependencies
└── .python-version              Python version for the project
```

## How to start

You need [Python](https://www.python.org/) 3.14 and [uv](https://docs.astral.sh/uv/) installed. After cloning the project:

```bash
uv sync
uv run fastapi dev
```

The API is then available at [http://127.0.0.1:8000/](http://127.0.0.1:8000/). Open [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health) to check that it is running. Interactive docs are at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

The frontend at [http://localhost:5173/](http://localhost:5173/) is allowed to call this API. The demo account is listed under Demo login.

## Routes

| Method and path | Purpose |
| --- | --- |
| `GET /health` | Process check |
| `POST /auth/login` | Accept the demo email and password and return a token |
| `POST /auth/signup` | Reject every sign-up attempt |
| `GET /auth/me` | Return the signed-in demo account for a valid token |
| `POST /auth/logout` | Acknowledge logout |
| `POST /tasks` | Create a task folder and return a task id |
| `GET /tasks/{taskId}` | Return the stored task, including status, for polling |
| `DELETE /tasks/{taskId}` | Delete the task folder |
| `GET /tasks/{taskId}/report` | Return the report object |
| `GET /tasks/{taskId}/report/images/{imageId}` | Return one image that the report object names |

The request and response contract is in [API.md](docs/API.md). Demo auth lives in `app/auth.py`. Task files live in `app/task_store.py`. Task routes live in `app/tasks.py`. Report routes live in `app/reports.py`. The FastAPI app is in `app/main.py`.
