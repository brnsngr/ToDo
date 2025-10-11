from apscheduler.schedulers.asyncio import AsyncIOScheduler
from datetime import date,timedelta
from sqlmodel import select
from database import get_session
from models import ToDo

scheduler = AsyncIOScheduler()

@scheduler.scheduled_job('interval',hours=10)
async def update_emergencies():
    async with get_session() as session:
        result = await session.exec(select(ToDo).where(ToDo.deadline <= date.today() + timedelta(days=3)))
        todos = result.all()
        today = date.today()

        for todo in todos:
            days_left = (todo.deadline-today).days

            if days_left==3 and todo.emergency<=3:
                todo.emergency=3
            elif days_left==2 and todo.emergency<=4:
                todo.emergency=4
            if days_left==1 and todo.emergency<=5:
                todo.emergency=5

        await session.commit()

def start_schedule():
    scheduler.start()