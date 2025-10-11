from contextlib import asynccontextmanager
from fastapi import  FastAPI,Depends,HTTPException,Response,Request
from database import init_db,get_session,engine
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from models import ToDo,User
from passlib.context import CryptContext
from jwt_token import create_token,verify_token
from config import settings
from scheduler import start_schedule
from datetime import datetime,date

@asynccontextmanager
async def lifespan(app:FastAPI):
    await init_db()
    start_schedule()
    yield
    await engine.dispose()


app = FastAPI(lifespan=lifespan)
pwd_context = CryptContext(schemes=["bcrypt"],deprecated="auto")





def hash_password(passwd:str) -> str:
    return pwd_context.hash(passwd)

def verify_password(plain_passwd:str,hashed_passwd:str) -> bool:
    return pwd_context.verify(plain_passwd,hashed_passwd)

@app.get('/dashboard')
async def dashboard(request:Request,session:AsyncSession = Depends(get_session)):
    token = request.cookies.get("access_token")
    if not token:
        raise HTTPException(status_code=401,detail="Not authenticated")

    user_id = verify_token(token)
    result_user = await session.exec(select(User).where(User.id == user_id))
    user = result_user.first()
    if not user:
        raise HTTPException(status_code=404,detail="User not found.")
    result_todos = await session.exec(select(ToDo).where(ToDo.user_id == user.id))
    todos = result_todos.all()
    return {"User":user,"Todos":todos}



@app.post('/create-todo')
async def create_todo(todo:ToDo,request:Request,session:AsyncSession = Depends(get_session)):
    token = request.cookies.get("access_token")
    if not token:
        raise HTTPException(status_code=401, detail="Not authenticated")
    if isinstance(todo.deadline,str):
        try:
            todo.deadline = datetime.strptime(todo.deadline,"%Y-%m-%d").date()
        except ValueError:
            raise HTTPException(status_code=400,detail="Invalid date format.Use YYYY-MM-DD")
    user_id = verify_token(token)
    todo.user_id = user_id
    session.add(todo)
    await session.commit()
    await session.refresh(todo)
    return {"msg":"Creating ToDo successfully "}





@app.delete('/delete-todo')
async def delete_todo(todo:ToDo,request:Request,session:AsyncSession = Depends(get_session)):
    token = request.cookies.get("access_token")
    if not token:
        raise HTTPException(status_code=401, detail="Not authenticated")
    user_id = verify_token(token)
    if todo.user_id != user_id:
        raise HTTPException(status_code=403, detail="You are not allowed to delete this ToDo")
    result_todo = await session.exec(select(ToDo).where(ToDo.id == todo.id))
    if not result_todo:
        raise HTTPException(status_code=404, detail="ToDo is not founded")
    existing_todo = result_todo.first()
    await session.delete(existing_todo)
    await session.commit()

    return {"msg:Deleting ToDo successfully"}










@app.post('/register')
async def register(user:User,response:Response,session:AsyncSession = Depends(get_session)):
    result_user = await session.exec(select(User).where(User.username == user.username))
    existing_user = result_user.first()
    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Username already taken"
        )
    user.password = hash_password(user.password)

    session.add(user)
    await session.commit()
    await session.refresh(user)
    token = create_token({"id":user.id})
    response.set_cookie(
        key="access_token",
        value=token,
        httponly=True,
        secure=not settings.DEBUG,
        samesite="strict"
    )
    return {"msg": "User registered successfully"}


@app.post('/login')
async def login(user:User,response:Response,session:AsyncSession = Depends(get_session)):
    result_user = await session.exec(select(User).where(User.username == user.username))
    existing_user = result_user.first()
    if not existing_user or not verify_password(user.password,existing_user.password) :
        raise HTTPException(status_code=401,detail="Invalid username or password")
    token = create_token({"id":existing_user.id})
    response.set_cookie(
        key="access_token",
        value=token,
        httponly=True,
        secure=not settings.DEBUG,
        samesite="strict"
    )
    return {"msg": "Login successful","token":token}


