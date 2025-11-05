from sqlalchemy import Column,Integer,String,Float, ForeignKey, Boolean
# from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import declarative_base

from sqlalchemy.orm import relationship
# from database import Base


Base = declarative_base()

class Product(Base):

    __tablename__="product"
    id=Column(Integer,primary_key=True,index=True, autoincrement=True)
    name=Column(String)
    description=Column(String)
    price=Column(Float)
    quantity=Column(Integer)

class User(Base):
    __tablename__ = "users"
    __allow_unmapped__ = True  # 👈 allow legacy syntax

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    password = Column(String)
    role = Column(String, default="user")  # 👈 add this
    tasks = relationship("Task", back_populates="owner")

class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    description = Column(String)
    status = Column(String, default="pending")
    owner_id = Column(Integer, ForeignKey("users.id"))

    owner = relationship("User", back_populates="tasks")



