from fastapi import  FastAPI,Depends,HTTPException,Response,Request
from database import engine
from sqlmodel import SQLModel,Session,select
from models import ToDo,User
from passlib.context import CryptContext
from jwt_token import create_token,verify_token

app = FastAPI()
SQLModel.metadata.create_all(engine)

pwd_context = CryptContext(schemes=["bcrypt"],deprecated="auto")

def hash_password(passwd:str) -> str:
    return pwd_context.hash(passwd)

def verify_password(plain_passwd:str,hashed_passwd:str) -> bool:
    return pwd_context.verify(plain_passwd,hashed_passwd)


def get_session():
    with Session(engine) as session:
        yield session


@app.get('/dashboard')
async def dashboard(request:Request,session:Session = Depends(get_session)):
    token = request.cookies.get("access_token")
    if not token:
        raise HTTPException(status_code=401,detail="Not authenticated")

    user_id = verify_token(token)
    user = session.exec(select(User).where(User.id == user_id)).first()
    todos = session.exec(select(ToDo).where(ToDo.user_id == user.id)).all()
    return {"User":user,"Todos":todos}



@app.post('/create-todo')
async def create_todo(todo:ToDo,request:Request,session:Session = Depends(get_session)):
    token = request.cookies.get("access_token")
    if not token:
        raise HTTPException(status_code=401, detail="Not authenticated")
    user_id = verify_token(token)
    todo.user_id = user_id
    session.add(todo)
    session.commit()
    session.refresh(todo)
    return todo

@app.post('/register')
async def register(user:User,session:Session = Depends(get_session)):
    existing_user = session.exec(select(User).where(User.username == user.username)).first()
    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Username already taken"
        )
    user.password = hash_password(user.password)

    session.add(user)
    session.commit()
    session.refresh(user)
    return {"msg": "User registered successfully"}


@app.post('/login')
async def login(user:User,response:Response,session:Session = Depends(get_session)):
    existing_user = session.exec(select(User).where(User.username == user.username)).first()
    if not existing_user or not verify_password(user.password,existing_user.password) :
        raise HTTPException(status_code=401,detail="Invalid username or password")
    token = create_token({"id":existing_user.id})
    response.set_cookie(
        key="access_token",
        value=token,
        httponly=True,
        secure=True,
        samesite="Strict"
    )
    return {"msg": "Login successful","token":token}


