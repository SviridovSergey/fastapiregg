from fastapi import FastAPI, HTTPException, Request, Form
from pydantic import BaseModel
from typing import Optional
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

app = FastAPI(title="Reg api")

# Добавляем templates для HTML страниц
templates = Jinja2Templates(directory="templates")

user_db = {}

class UserReg(BaseModel):
    username: str
    email: Optional[str] = None
    password: str  
    message: str

class UserResponse(BaseModel):
    username: str
    email: Optional[str] = None
    message: str

# Главная страница с формой
@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

# Страница регистрации
@app.get("/register-page", response_class=HTMLResponse)
async def register_page(request: Request):
    return templates.TemplateResponse("register.html", {"request": request})

# Страница логина
@app.get("/login-page", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

# API регистрации (JSON)
@app.post("/register", response_model=UserResponse)
async def register_user(user: UserReg):
    if user.username in user_db:
        raise HTTPException(status_code=400, detail="username already reg")
    
    user_db[user.username] = {
        "username": user.username,
        "email": user.email,
        "password": user.password
    }

    return UserResponse(
        username=user.username,
        email=user.email,
        message="user successfully registered"
    )

# Форма регистрации (из HTML формы)
@app.post("/register-form")
async def register_form(
    username: str = Form(...),
    email: str = Form(None),
    password: str = Form(...),
    message: str = Form(...)
):
    if username in user_db:
        return HTMLResponse("""
            <html><body>
            <h2>Ошибка: пользователь уже существует!</h2>
            <a href="/register-page">Назад к регистрации</a>
            </body></html>
        """)
    
    user_db[username] = {
        "username": username,
        "email": email,
        "password": password
    }

    return HTMLResponse(f"""
        <html><body>
        <h2>Успешная регистрация!</h2>
        <p>Пользователь {username} зарегистрирован</p>
        <a href="/login-page">Войти</a> | 
        <a href="/">На главную</a>
        </body></html>
    """)

# Форма логина (из HTML формы)
@app.post("/login-form")
async def login_form(
    username: str = Form(...),
    password: str = Form(...)
):
    if username not in user_db:
        return HTMLResponse("""
            <html><body>
            <h2>Ошибка: пользователь не найден!</h2>
            <a href="/login-page">Назад к входу</a>
            </body></html>
        """)
    
    user = user_db[username]
    if user["password"] != password:
        return HTMLResponse("""
            <html><body>
            <h2>Ошибка: неверный пароль!</h2>
            <a href="/login-page">Назад к входу</a>
            </body></html>
        """)
    
    return HTMLResponse(f"""
        <html><body>
        <h2>Успешный вход!</h2>
        <p>Добро пожаловать, {username}!</p>
        <a href="/users">Посмотреть всех пользователей</a> | 
        <a href="/">На главную</a>
        </body></html>
    """)

# API логина (JSON)
@app.get("/login")
async def login(username: str, password: str):
    if username not in user_db:
        raise HTTPException(status_code=404, detail="User not found")
    
    user = user_db[username]
    if user["password"] != password:
        raise HTTPException(status_code=401, detail="Invalid password")
    
    return {"message": "login success", "username": username}

@app.get("/users")
async def get_users():
    return user_db

# Страница со списком пользователей
@app.get("/users-page", response_class=HTMLResponse)
async def users_page(request: Request):
    return templates.TemplateResponse("users.html", {
        "request": request, 
        "users": user_db
    })