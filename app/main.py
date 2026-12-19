import json, logging, time
from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel
from prometheus_fastapi_instrumentator import Instrumentator
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor, ConsoleSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.sdk.resources import Resource


# --- Logs JSON structurés ---
class JsonFormatter(logging.Formatter):
    def format(self, r):
        d = {"time": self.formatTime(r), "level": r.levelname, "msg": r.getMessage()}
        d.update(getattr(r, "data", {}))
        return json.dumps(d)

handler = logging.StreamHandler()
handler.setFormatter(JsonFormatter())
log = logging.getLogger("api")
log.setLevel(logging.INFO)
log.addHandler(handler)

# --- Tracing ---
provider = TracerProvider(resource=Resource.create({"service.name": "task-api"}))
provider.add_span_processor(SimpleSpanProcessor(ConsoleSpanExporter()))
trace.set_tracer_provider(provider)

app = FastAPI(title="Task API")
FastAPIInstrumentor.instrument_app(app)
Instrumentator().instrument(app).expose(app)  # /metrics

@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.time()
    try:
        response = await call_next(request)
    except Exception:
        log.error("unhandled error", extra={"data": {"path": request.url.path}})
        raise
    log.info("request", extra={"data": {
        "method": request.method, "path": request.url.path,
        "status": response.status_code,
        "duration_ms": round((time.time() - start) * 1000, 2)}})
    return response

# --- CRUD ---
class Task(BaseModel):
    title: str
    done: bool = False

tasks: dict[int, Task] = {}
counter = 0

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/tasks")
def list_tasks():
    return tasks

@app.post("/tasks", status_code=201)
def create_task(task: Task):
    global counter
    counter += 1
    tasks[counter] = task
    return {"id": counter, **task.model_dump()}

@app.get("/tasks/{task_id}")
def get_task(task_id: int):
    if task_id not in tasks:
        raise HTTPException(404, "Task not found")
    return tasks[task_id]

@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int):
    if tasks.pop(task_id, None) is None:
        raise HTTPException(404, "Task not found")