# AccessAIble-Backend

## Documentation

[API](docs/API.md)

AccessAIble-Backend is the FastAPI server for AccessAIble. It exposes `GET /health` and the draft task routes the frontend uses: create a task, read a task, cancel, and load that task's report. CORS allows `http://localhost:5173` and `http://127.0.0.1:5173`.

A created task is stored under `data/tasks/{taskId}/` and stays `queued`. There is no worker yet, so a task does not open a browser or write a report.

## Repository structure

```text
AccessAIble-Backend/
├── app/
│   ├── main.py                  FastAPI app, CORS, and GET /health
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

The frontend at [http://localhost:5173/](http://localhost:5173/) is allowed to call this API.

## Routes

| Method and path | Purpose |
| --- | --- |
| `GET /health` | Process check |
| `POST /tasks` | Create a task folder and return a task id |
| `GET /tasks/{taskId}` | Return the stored task, including status, for polling |
| `DELETE /tasks/{taskId}` | Delete the task folder |
| `GET /tasks/{taskId}/report` | Return the report object |
| `GET /tasks/{taskId}/report/images/{imageId}` | Return one image that the report object names |

The request and response contract is in [API.md](docs/API.md). Task files live in `app/task_store.py`. Task routes live in `app/tasks.py`. Report routes live in `app/reports.py`. The FastAPI app is in `app/main.py`.
