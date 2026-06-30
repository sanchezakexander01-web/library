from pydantic import BaseModel
from typing import Optional


class UserRegister(BaseModel):
    username: str
    password: str
    full_name: Optional[str] = None
    role: Optional[str] = 'child'
    security_question: Optional[str] = None
    security_answer: Optional[str] = None


class UserLogin(BaseModel):
    username: str
    password: str


class UserResponse(BaseModel):
    user_id: int
    username: str
    full_name: Optional[str]
    role: str
    is_first_login: bool

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse


class FaceLoginRequest(BaseModel):
    face_encoding: list


class PasswordRecovery(BaseModel):
    username: str
    security_answer: str
    new_password: str