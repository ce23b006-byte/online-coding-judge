from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .db import Base, engine

from .routes import auth, problems, submissions

app = FastAPI(title="Online Coding Judge API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)

app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(problems.router, prefix="/problems", tags=["problems"])
app.include_router(submissions.router, prefix="/submissions", tags=["submissions"])

@app.get("/health")
def health():
    return {"status": "ok"}
