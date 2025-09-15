


from pydantic import BaseModel
from datetime import datetime

class LoginIn(BaseModel):
    username: str
    password: str

class LoginOut(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int  # seconds

class RefreshIn(BaseModel):
    refresh_token: str

class RefreshOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int

class MeOut(BaseModel):
    id: int
    username: str
    email: str
    full_name: str | None = None
    role: str | None = None  # nếu dùng nhiều roles, có thể trả danh sách
    is_active: bool
    created_at: datetime
