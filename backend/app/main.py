from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import documents, entities, relationships, search, graph, dashboard, sources, agent


@asynccontextmanager
async def lifespan(app: FastAPI):
    from app.agent.checkpointer import setup_checkpointer, cleanup_checkpointer
    from app.services.scheduler import start_scheduler, shutdown_scheduler
    await setup_checkpointer()
    await start_scheduler()
    yield
    await shutdown_scheduler()
    await cleanup_checkpointer()


app = FastAPI(
    title="Senly - Research Intelligence Platform",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(documents.router, prefix="/api/v1/documents", tags=["documents"])
app.include_router(entities.router, prefix="/api/v1/entities", tags=["entities"])
app.include_router(relationships.router, prefix="/api/v1/relationships", tags=["relationships"])
app.include_router(search.router, prefix="/api/v1/search", tags=["search"])
app.include_router(graph.router, prefix="/api/v1/graph", tags=["graph"])
app.include_router(dashboard.router, prefix="/api/v1/dashboard", tags=["dashboard"])
app.include_router(sources.router, prefix="/api/v1/sources", tags=["sources"])
app.include_router(agent.router, prefix="/api/v1/agent", tags=["agent"])


@app.get("/api/health")
async def health():
    return {"status": "ok"}
