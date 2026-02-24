import asyncio
import httpx
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class Scheduler:
    def __init__(self, leader_url: str):
        self.leader_url = leader_url
        self.scheduler = AsyncIOScheduler()
        self.schedules = []
    
    def load_schedules(self, schedules: list):
        for schedule in schedules:
            self.add_schedule(
                name=schedule.get("name"),
                cron=schedule.get("cron"),
                task=schedule.get("task"),
                message=schedule.get("message")
            )
        self.scheduler.start()
        logger.info(f"Loaded {len(schedules)} schedules")
    
    def add_schedule(self, name: str, cron: str, task: str, message: str):
        trigger = CronTrigger.from_crontab(cron)
        self.scheduler.add_job(
            self._execute_task,
            trigger,
            args=[task, message],
            id=name,
            name=name
        )
        self.schedules.append({
            "name": name,
            "cron": cron,
            "task": task,
            "message": message
        })
    
    async def _execute_task(self, task: str, message: str):
        payload = {
            "role": "planer",
            "task": task,
            "message": message,
            "triggered_at": datetime.now().isoformat()
        }
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.leader_url}/dispatch",
                    json=payload,
                    timeout=30.0
                )
                logger.info(f"Task {task} sent to leader: {response.status_code}")
        except Exception as e:
            logger.error(f"Failed to send task to leader: {e}")
    
    def get_schedules(self):
        return self.schedules
    
    def stop(self):
        self.scheduler.shutdown()
