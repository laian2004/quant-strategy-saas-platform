from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.core.config import settings
from app.core.database import init_db
from app.api import auth, strategies, backtest


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(
    title="QuantSaaS - Quantitative Strategy Platform",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(strategies.router)
app.include_router(backtest.router)


@app.get("/api/health")
async def health():
    return {"status": "ok", "service": "QuantSaaS"}


@app.get("/api/templates")
async def get_templates():
    from app.templates.ma_cross import TEMPLATE as ma_template
    from app.templates.momentum import TEMPLATE as momentum_template
    return [ma_template, momentum_template]
