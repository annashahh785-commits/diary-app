from pydantic import BaseModel


# --------------------------------
# DIARY CREATE
# --------------------------------

class DiaryCreate(BaseModel):

    title: str
    content: str


# --------------------------------
# DIARY RESPONSE
# --------------------------------

class DiaryResponse(BaseModel):

    id: int
    title: str
    content: str
    created_at: object
    updated_at: object

    class Config:
        from_attributes = True


# --------------------------------
# USER CREATE
# --------------------------------

class UserCreate(BaseModel):

    username: str
    email: str
    password: str