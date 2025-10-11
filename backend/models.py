import datetime
from typing import Optional
from pydantic import field_validator
from  sqlmodel import SQLModel,Field
from datetime import date

class ToDo(SQLModel,table=True):
    id:Optional[int] = Field(primary_key=True)
    user_id:int
    title:str
    desc:str | None = Field(default=None)
    emergency:int = Field(ge=1,le=5)
    deadline:date | None = None



class User(SQLModel,table=True):
    id:Optional[int] = Field(primary_key=True)
    username:str = Field(index=True,unique=True)
    password:str

    @field_validator('password',mode='before')
    def validate_pass(cls,v:str) -> str:
        if len(v) < 6:
            raise ValueError("Password must be at least 6 characters long")
        if len(v.encode("utf-8")) > 72:
            raise ValueError("Password cannot be longer than 72 bytes")
        return v


