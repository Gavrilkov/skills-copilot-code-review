"""
Authentication endpoints for the High School Management System API
"""

from datetime import datetime, timedelta, timezone
import hashlib
import secrets

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel
from typing import Dict, Any

from ..database import sessions_collection, teachers_collection, verify_password

router = APIRouter(
    prefix="/auth",
    tags=["auth"]
)


class LoginRequest(BaseModel):
    username: str
    password: str


def session_hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def current_teacher(request: Request) -> Dict[str, Any]:
    token = request.cookies.get("session")
    session = sessions_collection.find_one({
        "_id": session_hash(token) if token else "",
        "expires_at": {"$gt": datetime.now(timezone.utc)},
    })
    teacher = teachers_collection.find_one({"_id": session["username"]}) if session else None
    if not teacher:
        raise HTTPException(status_code=401, detail="Authentication required")
    return teacher


def teacher_info(teacher: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "username": teacher["username"],
        "display_name": teacher["display_name"],
        "role": teacher["role"],
    }


@router.post("/login")
def login(credentials: LoginRequest, request: Request, response: Response) -> Dict[str, Any]:
    """Login a teacher account"""
    # Find the teacher in the database
    teacher = teachers_collection.find_one({"_id": credentials.username})

    # Verify password using Argon2 verifier from database.py
    if not teacher or not verify_password(teacher.get("password", ""), credentials.password):
        raise HTTPException(
            status_code=401, detail="Invalid username or password")

    old_token = request.cookies.get("session")
    if old_token:
        sessions_collection.delete_one({"_id": session_hash(old_token)})
    token = secrets.token_urlsafe(32)
    sessions_collection.insert_one({
        "_id": session_hash(token),
        "username": teacher["username"],
        "expires_at": datetime.now(timezone.utc) + timedelta(hours=12),
    })
    response.set_cookie(
        "session", token, max_age=12 * 60 * 60, httponly=True,
        secure=request.url.scheme == "https", samesite="strict", path="/",
    )
    return teacher_info(teacher)


@router.get("/check-session")
def check_session(teacher: Dict[str, Any] = Depends(current_teacher)) -> Dict[str, Any]:
    """Return the user associated with the current session."""
    return teacher_info(teacher)


@router.post("/logout")
def logout(request: Request, response: Response) -> Dict[str, str]:
    token = request.cookies.get("session")
    if token:
        sessions_collection.delete_one({"_id": session_hash(token)})
    response.delete_cookie("session", path="/")
    return {"message": "Signed out"}
