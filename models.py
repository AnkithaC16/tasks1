from pydantic import BaseModel
from typing import Optional


class Product(BaseModel):
    id: int | None = None   # ✅ make optional for creationid:int
    name:str
    description:str
    price:float
    quantity:int

class UserCreate(BaseModel):
    username:str
    password:str
    role: Optional[str] = "user"  # 👈 add this line

# class UserLogin(BaseModel):
#     email: str
#     password: str


class TaskBase(BaseModel):
    title: str
    description: str
    status: str = "pending"

class TaskCreate(TaskBase):
    pass

class TaskResponse(TaskBase):
    id: int
    owner_id: int

class Config:
    from_attributes = True

