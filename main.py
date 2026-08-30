
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from fastapi.security import (
    OAuth2PasswordBearer,
    OAuth2PasswordRequestForm
)

from database import engine, Base, get_db
from models import DiaryEntry, User
from schemas import DiaryCreate, DiaryResponse, UserCreate
from security import hash_password, verify_password
from auth import create_token, verify_token


# --------------------------------
# CREATE FASTAPI APP
# --------------------------------

app = FastAPI()


# --------------------------------
# CORS
# --------------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --------------------------------
# OAUTH2
# --------------------------------

oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="login"
)


# --------------------------------
# GET CURRENT USER
# --------------------------------

def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    try:
        payload = verify_token(token)

        user_id = payload["user_id"]

    except Exception:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

    user = db.query(User).filter(
        User.id == user_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=401,
            detail="User not found"
        )

    return user


# --------------------------------
# CREATE DATABASE TABLES
# --------------------------------

Base.metadata.create_all(bind=engine)


# --------------------------------
# HOME
# --------------------------------

@app.get("/")
def home():
    return {
        "message": "My Diary Backend is Working!"
    }


# --------------------------------
# ABOUT
# --------------------------------

@app.get("/about")
def about_func():
    return {
        "app": "Diary App",
        "version": "1.0",
        "description": "A simple diary management API"
    }


# --------------------------------
# HELLO
# --------------------------------

@app.get("/hello")
def hello_fun():
    return {
        "message": "Hello from my Diary API!"
    }


# --------------------------------
# CREATE DIARY
# --------------------------------

@app.post("/diary", response_model=DiaryResponse)
def create(
    diary: DiaryCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    new_diary = DiaryEntry(
        title=diary.title,
        content=diary.content,
        user_id=current_user.id
    )

    db.add(new_diary)
    db.commit()
    db.refresh(new_diary)

    return new_diary


# --------------------------------
# GET MY DIARIES
# --------------------------------

@app.get("/diary", response_model=list[DiaryResponse])
def read(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    diaries = db.query(DiaryEntry).filter(
        DiaryEntry.user_id == current_user.id
    ).all()

    return diaries


# --------------------------------
# GET ONE DIARY
# --------------------------------

@app.get("/diary/{id}", response_model=DiaryResponse)
def read_one(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    diary = db.query(DiaryEntry).filter(
        DiaryEntry.id == id,
        DiaryEntry.user_id == current_user.id
    ).first()

    if not diary:
        raise HTTPException(
            status_code=404,
            detail="Diary not found"
        )

    return diary


# --------------------------------
# UPDATE DIARY
# --------------------------------

@app.put("/diary/{id}", response_model=DiaryResponse)
def update(
    id: int,
    diary: DiaryCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    existing_diary = db.query(DiaryEntry).filter(
        DiaryEntry.id == id,
        DiaryEntry.user_id == current_user.id
    ).first()

    if not existing_diary:
        raise HTTPException(
            status_code=404,
            detail="Diary not found"
        )

    existing_diary.title = diary.title
    existing_diary.content = diary.content

    db.commit()
    db.refresh(existing_diary)

    return existing_diary


# --------------------------------
# DELETE DIARY
# --------------------------------

@app.delete("/diary/{id}")
def delete(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    diary = db.query(DiaryEntry).filter(
        DiaryEntry.id == id,
        DiaryEntry.user_id == current_user.id
    ).first()

    if not diary:
        raise HTTPException(
            status_code=404,
            detail="Diary not found"
        )

    db.delete(diary)
    db.commit()

    return {
        "message": "Diary deleted successfully"
    }


# --------------------------------
# REGISTER
# --------------------------------

@app.post("/register")
def create_acc(
    user: UserCreate,
    db: Session = Depends(get_db)
):

    existing_user = db.query(User).filter(
        (User.username == user.username) |
        (User.email == user.email)
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Username or email already exists"
        )

    hashed_password = hash_password(user.password)

    new_user = User(
        username=user.username,
        email=user.email,
        hashed_password=hashed_password
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {
        "message": "User registered successfully"
    }


# --------------------------------
# LOGIN
# --------------------------------

@app.post("/login")
def log(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):

    existing_user = db.query(User).filter(
        User.username == form_data.username
    ).first()

    if not existing_user:
        raise HTTPException(
            status_code=401,
            detail="User not found"
        )

    if not verify_password(
        form_data.password,
        existing_user.hashed_password
    ):
        raise HTTPException(
            status_code=401,
            detail="Incorrect password"
        )

    token = create_token({
        "user_id": existing_user.id
    })

    return {
        "access_token": token,
        "token_type": "bearer",
        "username": existing_user.username
    }

