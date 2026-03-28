from pydantic import BaseModel, EmailStr, Field
from typing import Optional, Dict, Any
from datetime import datetime

class TaskCreate(BaseModel):
    type: str = Field(..., description="Тип задачи: send_email, generate_pdf")
    params: Dict[str, Any] = Field(default_factory=dict, description="Параметры задачи")

class TaskResponse(BaseModel):
    id: int
    type: str
    params: Dict[str, Any]
    status: str
    result: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class HealthResponse(BaseModel):
    status: str
    database: str
    timestamp: datetime