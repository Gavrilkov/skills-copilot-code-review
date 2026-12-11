"""Public announcements and authenticated management endpoints."""

from datetime import date, datetime, timezone
from typing import Optional
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, field_validator, model_validator

from ..database import announcements_collection
from .auth import current_teacher

router = APIRouter(prefix="/announcements", tags=["announcements"])


class AnnouncementInput(BaseModel):
    message: str = Field(min_length=1, max_length=1000)
    start_date: Optional[date] = None
    expiration_date: date

    @field_validator("message")
    @classmethod
    def clean_message(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Message is required")
        return value

    @model_validator(mode="after")
    def check_dates(self):
        if self.start_date and self.start_date > self.expiration_date:
            raise ValueError("Start date must not be after expiration date")
        return self


def serialize(document):
    return {
        "id": document["_id"],
        "message": document["message"],
        "start_date": document["start_date"],
        "expiration_date": document["expiration_date"],
    }


def document_data(announcement: AnnouncementInput):
    return {
        "message": announcement.message,
        "start_date": announcement.start_date.isoformat() if announcement.start_date else None,
        "expiration_date": announcement.expiration_date.isoformat(),
    }


@router.get("")
def active_announcements():
    """List announcements active today, using inclusive UTC calendar dates."""
    today = datetime.now(timezone.utc).date().isoformat()
    query = {
        "expiration_date": {"$gte": today},
        "$or": [{"start_date": None}, {"start_date": {"$lte": today}}],
    }
    return [serialize(item) for item in announcements_collection.find(query).sort("expiration_date", 1)]


@router.get("/manage", dependencies=[Depends(current_teacher)])
def list_announcements():
    """List all announcements, including scheduled and expired entries."""
    return [serialize(item) for item in announcements_collection.find().sort("expiration_date", -1)]


@router.post("", status_code=201, dependencies=[Depends(current_teacher)])
def create_announcement(announcement: AnnouncementInput):
    document = {"_id": uuid4().hex, **document_data(announcement)}
    announcements_collection.insert_one(document)
    return serialize(document)


@router.put("/{announcement_id}", dependencies=[Depends(current_teacher)])
def update_announcement(announcement_id: str, announcement: AnnouncementInput):
    document = document_data(announcement)
    result = announcements_collection.update_one({"_id": announcement_id}, {"$set": document})
    if not result.matched_count:
        raise HTTPException(status_code=404, detail="Announcement not found")
    return serialize({"_id": announcement_id, **document})


@router.delete("/{announcement_id}", status_code=204, dependencies=[Depends(current_teacher)])
def delete_announcement(announcement_id: str):
    result = announcements_collection.delete_one({"_id": announcement_id})
    if not result.deleted_count:
        raise HTTPException(status_code=404, detail="Announcement not found")
