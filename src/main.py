import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime
import logging

from .config import settings
from .database import init_db, get_db
from .models import Task, TaskStatus
from .schemas import TaskCreate, TaskResponse, HealthResponse
from .tasks import process_task

logging.basicConfig(level=getattr(logging, settings.LOG_LEVEL))
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await init_db()
    logger.info("Database initialized")
    yield
    # Shutdown
    pass

app = FastAPI(
    title="Async Microservice",
    description="Микросервис для обработки асинхронных задач",
    version="1.0.0",
    lifespan=lifespan
)

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Проверка здоровья сервиса"""
    return HealthResponse(
        status="ok",
        database="connected",
        timestamp=datetime.utcnow()
    )

@app.post("/tasks/", response_model=TaskResponse)
async def create_task(task_in: TaskCreate, db: AsyncSession = Depends(get_db)):
    """Создать новую задачу"""
    task = Task(type=task_in.type, params=task_in.params)
    db.add(task)
    await db.commit()
    await db.refresh(task)

    # Запускаем обработку в фонe (не ждем завершения)
    asyncio.create_task(process_task_and_update(task.id, task_in.type, task_in.params, db))

    return task.to_dict()

@app.get("/tasks/{task_id}", response_model=TaskResponse)
async def get_task(task_id: int, db: AsyncSession = Depends(get_db)):
    """Получить статус задачи"""
    from sqlalchemy import select
    result = await db.execute(select(Task).where(Task.id == task_id))
    task = result.scalar_one_or_none()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task.to_dict()

@app.get("/tasks/", response_model=list[TaskResponse])
async def list_tasks(limit: int = 20, db: AsyncSession = Depends(get_db)):
    """Список последних задач"""
    from sqlalchemy import select
    result = await db.execute(
        select(Task).order_by(Task.created_at.desc()).limit(limit)
    )
    tasks = result.scalars().all()
    return [t.to_dict() for t in tasks]

async def process_task_and_update(task_id: int, task_type: str, params: dict, db: AsyncSession):
    """Обработка задачи и обновление статуса"""
    try:
        # Получаем новую сессию (текущую нельзя использовать между контекстами)
        async with get_db() as new_db:
            # Обновляем статус на processing
            from sqlalchemy import select
            result = await new_db.execute(select(Task).where(Task.id == task_id))
            task = result.scalar_one()
            task.status = TaskStatus.processing
            await new_db.commit()

            # Обрабатываем
            result_data = await process_task(task_type, params)

            # Сохраняем результат
            task.status = TaskStatus.completed if result_data.get("status") != "error" else TaskStatus.failed
            task.result = str(result_data)
            await new_db.commit()

            logger.info(f"Task {task_id} completed with status: {task.status.value}")
    except Exception as e:
        logger.exception(f"Task {task_id} failed")
        try:
            async with get_db() as new_db:
                from sqlalchemy import select
                result = await new_db.execute(select(Task).where(Task.id == task_id))
                task = result.scalar_one()
                task.status = TaskStatus.failed
                task.result = str({"error": str(e)})
                await new_db.commit()
        except Exception:
            pass