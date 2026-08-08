from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..auth import current_user
from ..db import get_db
from ..models import Problem, Submission, User
from ..runner import run_submission
from ..schemas import SubmissionCreate, SubmissionResponse

router = APIRouter()

@router.post("/", response_model=SubmissionResponse)
def submit(
    data: SubmissionCreate,
    db: Session = Depends(get_db),
    user: User = Depends(current_user),
):
    problem = db.get(Problem, data.problem_id)
    if not problem:
        raise HTTPException(404, "Problem not found")
    if data.language.lower() not in {"python", "cpp"}:
        raise HTTPException(400, "Only Python and C++ are supported")

    submission = Submission(
        user_id=user.id,
        problem_id=problem.id,
        language=data.language.lower(),
        source_code=data.source_code,
        status="PENDING",
    )
    db.add(submission)
    db.commit()
    db.refresh(submission)

    total_ms = 0
    status = "ACCEPTED"
    for case in problem.test_cases:
        result, elapsed = run_submission(
            data.language,
            data.source_code,
            case.input_data,
            case.expected_output,
        )
        total_ms += elapsed
        if result != "ACCEPTED":
            status = result
            break

    submission.status = status
    submission.execution_time_ms = total_ms
    db.commit()
    db.refresh(submission)
    return submission

@router.get("/mine", response_model=list[SubmissionResponse])
def my_submissions(
    db: Session = Depends(get_db),
    user: User = Depends(current_user),
):
    return (
        db.query(Submission)
        .filter(Submission.user_id == user.id)
        .order_by(Submission.created_at.desc())
        .all()
    )
