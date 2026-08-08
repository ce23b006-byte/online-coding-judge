from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..auth import current_user
from ..db import get_db
from ..models import Problem, TestCase, User
from ..schemas import ProblemCreate, ProblemResponse

router = APIRouter()

@router.get("/", response_model=list[ProblemResponse])
def list_problems(db: Session = Depends(get_db)):
    return db.query(Problem).order_by(Problem.id).all()

@router.get("/{problem_id}", response_model=ProblemResponse)
def get_problem(problem_id: int, db: Session = Depends(get_db)):
    problem = db.get(Problem, problem_id)
    if not problem:
        raise HTTPException(404, "Problem not found")
    return problem

@router.post("/", response_model=ProblemResponse)
def create_problem(
    data: ProblemCreate,
    db: Session = Depends(get_db),
    user: User = Depends(current_user),
):
    # Simple development-project admin rule.
    if user.username != "admin":
        raise HTTPException(403, "Admin access required")
    problem = Problem(
        title=data.title,
        description=data.description,
        difficulty=data.difficulty,
        starter_code=data.starter_code,
    )
    problem.test_cases = [
        TestCase(input_data=x["input"], expected_output=x["output"])
        for x in data.test_cases
    ]
    db.add(problem)
    db.commit()
    db.refresh(problem)
    return problem
