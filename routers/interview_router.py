from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from schemas import (
    InterviewActionResponse,
    InterviewCreate,
    InterviewResponse,
    InterviewUpdate,
)
from services.interview_service import InterviewService

router = APIRouter(prefix="/interviews", tags=["Interviews"])


@router.get("", response_model=list[InterviewResponse])
def get_all_interviews(db: Session = Depends(get_db)):
    service = InterviewService(db)
    return service.get_all()


@router.get("/{interview_id}", response_model=InterviewResponse)
def get_interview(interview_id: int, db: Session = Depends(get_db)):
    service = InterviewService(db)
    try:
        return service.get_by_id(interview_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post("", response_model=InterviewActionResponse)
def create_interview(payload: InterviewCreate, db: Session = Depends(get_db)):
    service = InterviewService(db)
    try:
        interview, message = service.create_interview(payload)
        return {"message": message, "data": interview}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/{interview_id}", response_model=InterviewActionResponse)
def update_interview(interview_id: int, payload: InterviewUpdate, db: Session = Depends(get_db)):
    service = InterviewService(db)
    try:
        interview, message = service.update_interview(interview_id, payload)
        return {"message": message, "data": interview}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{interview_id}", response_model=InterviewActionResponse)
def cancel_interview(interview_id: int, db: Session = Depends(get_db)):
    service = InterviewService(db)
    try:
        interview, message = service.cancel_interview(interview_id)
        return {"message": message, "data": interview}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{interview_id}/retry-sync", response_model=InterviewActionResponse)
def retry_sync(interview_id: int, db: Session = Depends(get_db)):
    service = InterviewService(db)
    try:
        interview, message = service.retry_sync(interview_id)
        return {"message": message, "data": interview}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))