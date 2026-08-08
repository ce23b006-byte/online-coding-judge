from datetime import datetime
from pydantic import BaseModel, EmailStr, Field

class RegisterRequest(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(min_length=6, max_length=100)

class LoginRequest(BaseModel):
    username: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"

class ProblemCreate(BaseModel):
    title: str
    description: str
    difficulty: str
    starter_code: str = ""
    test_cases: list[dict[str, str]]

class ProblemResponse(BaseModel):
    id: int
    title: str
    description: str
    difficulty: str
    starter_code: str

    class Config:
        from_attributes = True

class SubmissionCreate(BaseModel):
    problem_id: int
    language: str
    source_code: str = Field(min_length=1, max_length=50000)

class SubmissionResponse(BaseModel):
    id: int
    problem_id: int
    language: str
    status: str
    execution_time_ms: int | None
    created_at: datetime

    class Config:
        from_attributes = True
