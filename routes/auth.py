from fastapi import APIRouter
from pydantic import BaseModel
from controllers import auth_controller

router = APIRouter(prefix="/auth", tags=["authentication"])

class SignupRequest(BaseModel):
    username: str
    password: str

class LoginRequest(BaseModel):
    username: str
    password: str

@router.post("/signup", status_code=201)
async def signup(data: SignupRequest):
    return await auth_controller.signup(data.username, data.password)

@router.post("/login")
async def login(data: LoginRequest):
    return await auth_controller.login(data.username, data.password)