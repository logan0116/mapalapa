import os
import httpx
from contextlib import asynccontextmanager
from fastapi import FastAPI
import yaml

from .scheduler import Scheduler
from .agent import create_planer_agent


@asynccontextmanager
async def lifespan(app: FastAPI):
    leader_url = os.getenv("LEADER_URL", "http://leader:8002")
    config_path = os.getenv("CONFIG_PATH", "/app/config/schedule.yaml")
    
    app.state.leader_url = leader_url
    app.state.scheduler = Scheduler(leader_url)
    
    if os.path.exists(config_path):
        with open(config_path, "r") as f:
            config = yaml.safe_load(f)
        app.state.scheduler.load_schedules(config.get("schedules", []))
    
    app.state.agent = create_planer_agent()
    
    yield
    
    app.state.scheduler.stop()


app = FastAPI(title="Planer", lifespan=lifespan)


@app.get("/health")
async def health():
    return {"status": "healthy", "role": "planer"}


@app.get("/schedules")
async def get_schedules():
    return app.state.scheduler.get_schedules()
