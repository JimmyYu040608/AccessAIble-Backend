# AccessAIble-Backend

AccessAIble-Backend is the FastAPI server for AccessAIble. Today it exposes `GET /health` and allows CORS from `http://localhost:5173`.

## How to start

You need [Python](https://www.python.org/) 3.14 and [uv](https://docs.astral.sh/uv/) installed. After cloning the project:

```bash
uv sync
uv run fastapi dev
```

The API is then available at [http://127.0.0.1:8000/](http://127.0.0.1:8000/). Open [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health) to check that it is running. Interactive docs are at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

The frontend at [http://localhost:5173/](http://localhost:5173/) is allowed to call this API.
