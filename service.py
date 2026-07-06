from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """0aN2Etb4yU-PYbwxFkA1rgrWqC5vEg-p5hRvviEWALg="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_user_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.UserProfiles)

    user_profiles_all = query.all()
    user_profiles_all = (
        [new_data.to_dict() for new_data in user_profiles_all]
        if user_profiles_all
        else user_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_all": user_profiles_all},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_timesheets(
    request: Request,
    db: Session,
):

    query = db.query(models.Timesheets)

    timesheets_all = query.all()
    timesheets_all = (
        [new_data.to_dict() for new_data in timesheets_all]
        if timesheets_all
        else timesheets_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"timesheets_all": timesheets_all},
    }
    return res


async def get_projects(
    request: Request,
    db: Session,
):

    query = db.query(models.Projects)

    projects_all = query.all()
    projects_all = (
        [new_data.to_dict() for new_data in projects_all]
        if projects_all
        else projects_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"projects_all": projects_all},
    }
    return res


async def get_project_tasks(
    request: Request,
    db: Session,
):

    query = db.query(models.ProjectTasks)

    project_tasks_all = query.all()
    project_tasks_all = (
        [new_data.to_dict() for new_data in project_tasks_all]
        if project_tasks_all
        else project_tasks_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"project_tasks_all": project_tasks_all},
    }
    return res


async def get_time_entries(
    request: Request,
    db: Session,
):

    query = db.query(models.TimeEntries)

    time_entries_all = query.all()
    time_entries_all = (
        [new_data.to_dict() for new_data in time_entries_all]
        if time_entries_all
        else time_entries_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"time_entries_all": time_entries_all},
    }
    return res


async def get_time_entries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TimeEntries)
    query = query.filter(and_(models.TimeEntries.id == id))

    time_entries_one = query.first()

    time_entries_one = (
        (
            time_entries_one.to_dict()
            if hasattr(time_entries_one, "to_dict")
            else vars(time_entries_one)
        )
        if time_entries_one
        else time_entries_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"time_entries_one": time_entries_one},
    }
    return res


async def get_project_tasks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProjectTasks)
    query = query.filter(and_(models.ProjectTasks.id == id))

    project_tasks_one = query.first()

    project_tasks_one = (
        (
            project_tasks_one.to_dict()
            if hasattr(project_tasks_one, "to_dict")
            else vars(project_tasks_one)
        )
        if project_tasks_one
        else project_tasks_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"project_tasks_one": project_tasks_one},
    }
    return res


async def post_time_entries(
    request: Request,
    db: Session,
    raw_data: schemas.PostTimeEntries,
):
    timesheet_id: Union[int, float] = raw_data.timesheet_id
    project_id: Union[int, float] = raw_data.project_id
    task_id: Union[int, float] = raw_data.task_id
    entry_date_dt: str = convert_to_datetime(raw_data.entry_date_dt)
    hours_worked: float = raw_data.hours_worked
    notes: str = raw_data.notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "notes": notes,
        "task_id": task_id,
        "project_id": project_id,
        "hours_worked": hours_worked,
        "timesheet_id": timesheet_id,
        "created_at_dt": created_at_dt,
        "entry_date_dt": entry_date_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_time_entries = models.TimeEntries(**record_to_be_added)
    db.add(new_time_entries)
    db.commit()
    db.refresh(new_time_entries)
    time_entries_inserted_record = new_time_entries.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"time_entries_inserted_record": time_entries_inserted_record},
    }
    return res


async def get_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    user_profiles_one = query.first()

    user_profiles_one = (
        (
            user_profiles_one.to_dict()
            if hasattr(user_profiles_one, "to_dict")
            else vars(user_profiles_one)
        )
        if user_profiles_one
        else user_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_one": user_profiles_one},
    }
    return res


async def post_user_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    role: str = raw_data.role
    department: str = raw_data.department
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "role": role,
        "user_id": user_id,
        "full_name": full_name,
        "department": department,
        "created_at_dt": created_at_dt,
    }
    new_user_profiles = models.UserProfiles(**record_to_be_added)
    db.add(new_user_profiles)
    db.commit()
    db.refresh(new_user_profiles)
    user_profiles_inserted_record = new_user_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_inserted_record": user_profiles_inserted_record},
    }
    return res


async def put_user_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    role: str = raw_data.role
    department: str = raw_data.department
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))
    user_profiles_edited_record = query.first()

    if user_profiles_edited_record:
        for key, value in {
            "id": id,
            "role": role,
            "user_id": user_id,
            "full_name": full_name,
            "department": department,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(user_profiles_edited_record, key, value)

        db.commit()

        db.refresh(user_profiles_edited_record)

        user_profiles_edited_record = (
            user_profiles_edited_record.to_dict()
            if hasattr(user_profiles_edited_record, "to_dict")
            else vars(user_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_edited_record": user_profiles_edited_record},
    }
    return res


async def delete_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_profiles_deleted = record_to_delete.to_dict()
    else:
        user_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_deleted": user_profiles_deleted},
    }
    return res


async def get_projects_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Projects)
    query = query.filter(and_(models.Projects.id == id))

    projects_one = query.first()

    projects_one = (
        (
            projects_one.to_dict()
            if hasattr(projects_one, "to_dict")
            else vars(projects_one)
        )
        if projects_one
        else projects_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"projects_one": projects_one},
    }
    return res


async def post_projects(
    request: Request,
    db: Session,
    raw_data: schemas.PostProjects,
):
    name: str = raw_data.name
    description: str = raw_data.description
    client_name: str = raw_data.client_name
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "status": status,
        "client_name": client_name,
        "description": description,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_projects = models.Projects(**record_to_be_added)
    db.add(new_projects)
    db.commit()
    db.refresh(new_projects)
    projects_inserted_record = new_projects.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"projects_inserted_record": projects_inserted_record},
    }
    return res


async def put_projects_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProjectsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    description: str = raw_data.description
    client_name: str = raw_data.client_name
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Projects)
    query = query.filter(and_(models.Projects.id == id))
    projects_edited_record = query.first()

    if projects_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "status": status,
            "client_name": client_name,
            "description": description,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(projects_edited_record, key, value)

        db.commit()

        db.refresh(projects_edited_record)

        projects_edited_record = (
            projects_edited_record.to_dict()
            if hasattr(projects_edited_record, "to_dict")
            else vars(projects_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"projects_edited_record": projects_edited_record},
    }
    return res


async def delete_projects_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Projects)
    query = query.filter(and_(models.Projects.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        projects_deleted = record_to_delete.to_dict()
    else:
        projects_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"projects_deleted": projects_deleted},
    }
    return res


async def get_timesheets_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Timesheets)
    query = query.filter(and_(models.Timesheets.id == id))

    timesheets_one = query.first()

    timesheets_one = (
        (
            timesheets_one.to_dict()
            if hasattr(timesheets_one, "to_dict")
            else vars(timesheets_one)
        )
        if timesheets_one
        else timesheets_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"timesheets_one": timesheets_one},
    }
    return res


async def post_timesheets(
    request: Request,
    db: Session,
    raw_data: schemas.PostTimesheets,
):
    user_id: Union[int, float] = raw_data.user_id
    week_start_date_dt: str = convert_to_datetime(raw_data.week_start_date_dt)
    week_end_date_dt: str = convert_to_datetime(raw_data.week_end_date_dt)
    status: str = raw_data.status
    reviewer_id: Union[int, float] = raw_data.reviewer_id
    reviewer_comment: str = raw_data.reviewer_comment
    submitted_at_dt: str = convert_to_datetime(raw_data.submitted_at_dt)
    reviewed_at_dt: str = convert_to_datetime(raw_data.reviewed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "status": status,
        "user_id": user_id,
        "reviewer_id": reviewer_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "reviewed_at_dt": reviewed_at_dt,
        "submitted_at_dt": submitted_at_dt,
        "reviewer_comment": reviewer_comment,
        "week_end_date_dt": week_end_date_dt,
        "week_start_date_dt": week_start_date_dt,
    }
    new_timesheets = models.Timesheets(**record_to_be_added)
    db.add(new_timesheets)
    db.commit()
    db.refresh(new_timesheets)
    timesheets_inserted_record = new_timesheets.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"timesheets_inserted_record": timesheets_inserted_record},
    }
    return res


async def put_timesheets_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTimesheetsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    week_start_date_dt: str = convert_to_datetime(raw_data.week_start_date_dt)
    week_end_date_dt: str = convert_to_datetime(raw_data.week_end_date_dt)
    status: str = raw_data.status
    reviewer_id: Union[int, float] = raw_data.reviewer_id
    reviewer_comment: str = raw_data.reviewer_comment
    submitted_at_dt: str = convert_to_datetime(raw_data.submitted_at_dt)
    reviewed_at_dt: str = convert_to_datetime(raw_data.reviewed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Timesheets)
    query = query.filter(and_(models.Timesheets.id == id))
    timesheets_edited_record = query.first()

    if timesheets_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "user_id": user_id,
            "reviewer_id": reviewer_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "reviewed_at_dt": reviewed_at_dt,
            "submitted_at_dt": submitted_at_dt,
            "reviewer_comment": reviewer_comment,
            "week_end_date_dt": week_end_date_dt,
            "week_start_date_dt": week_start_date_dt,
        }.items():
            setattr(timesheets_edited_record, key, value)

        db.commit()

        db.refresh(timesheets_edited_record)

        timesheets_edited_record = (
            timesheets_edited_record.to_dict()
            if hasattr(timesheets_edited_record, "to_dict")
            else vars(timesheets_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"timesheets_edited_record": timesheets_edited_record},
    }
    return res


async def delete_timesheets_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Timesheets)
    query = query.filter(and_(models.Timesheets.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        timesheets_deleted = record_to_delete.to_dict()
    else:
        timesheets_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"timesheets_deleted": timesheets_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJzYXRoaXNoa3VtYXJkY3V0c0BnbWFpbC5jb20iLCAidXNlcl9pZCI6ICJhYTRlZTliNTA1NWY0YWUwYTA5NWQwMzBhNjcyMDEyMSIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICJzYXRoaXNoa3VtYXJEY3V0cyIsICJzaWdudXBfcXVlc3Rpb24iOiAzLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4Mzk0Nzk2NiwgImV4cGlyeV90aW1lIjogMTc4Mzk0Nzk2Nn3NQejZKlUQVPrz4Q9TEPoG7K-VksYeR5Z7PkQ383JEzjLbzpPreew8STbQnMUOnn_e6SSx_tP6__JpGw3qmuIJ",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_42f5c8cb7c8e4b208d2f498ff3e5bb43",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_project_tasks(
    request: Request,
    db: Session,
    raw_data: schemas.PostProjectTasks,
):
    project_id: Union[int, float] = raw_data.project_id
    name: str = raw_data.name
    description: str = raw_data.description
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "status": status,
        "project_id": project_id,
        "description": description,
        "created_at_dt": created_at_dt,
    }
    new_project_tasks = models.ProjectTasks(**record_to_be_added)
    db.add(new_project_tasks)
    db.commit()
    db.refresh(new_project_tasks)
    project_tasks_inserted_record = new_project_tasks.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"project_tasks_inserted_record": project_tasks_inserted_record},
    }
    return res


async def put_project_tasks_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProjectTasksId,
):
    id: str = raw_data.id
    project_id: Union[int, float] = raw_data.project_id
    name: str = raw_data.name
    description: str = raw_data.description
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ProjectTasks)
    query = query.filter(and_(models.ProjectTasks.id == id))
    project_tasks_edited_record = query.first()

    if project_tasks_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "status": status,
            "project_id": project_id,
            "description": description,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(project_tasks_edited_record, key, value)

        db.commit()

        db.refresh(project_tasks_edited_record)

        project_tasks_edited_record = (
            project_tasks_edited_record.to_dict()
            if hasattr(project_tasks_edited_record, "to_dict")
            else vars(project_tasks_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"project_tasks_edited_record": project_tasks_edited_record},
    }
    return res


async def delete_project_tasks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProjectTasks)
    query = query.filter(and_(models.ProjectTasks.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        project_tasks_deleted = record_to_delete.to_dict()
    else:
        project_tasks_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"project_tasks_deleted": project_tasks_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """0aN2Etb4yU-PYbwxFkA1rgrWqC5vEg-p5hRvviEWALg="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def put_time_entries_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTimeEntriesId,
):
    id: str = raw_data.id
    timesheet_id: Union[int, float] = raw_data.timesheet_id
    project_id: Union[int, float] = raw_data.project_id
    task_id: Union[int, float] = raw_data.task_id
    entry_date_dt: str = convert_to_datetime(raw_data.entry_date_dt)
    hours_worked: float = raw_data.hours_worked
    notes: str = raw_data.notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.TimeEntries)
    query = query.filter(and_(models.TimeEntries.id == id))
    time_entries_edited_record = query.first()

    if time_entries_edited_record:
        for key, value in {
            "id": id,
            "notes": notes,
            "task_id": task_id,
            "project_id": project_id,
            "hours_worked": hours_worked,
            "timesheet_id": timesheet_id,
            "created_at_dt": created_at_dt,
            "entry_date_dt": entry_date_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(time_entries_edited_record, key, value)

        db.commit()

        db.refresh(time_entries_edited_record)

        time_entries_edited_record = (
            time_entries_edited_record.to_dict()
            if hasattr(time_entries_edited_record, "to_dict")
            else vars(time_entries_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"time_entries_edited_record": time_entries_edited_record},
    }
    return res


async def delete_time_entries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TimeEntries)
    query = query.filter(and_(models.TimeEntries.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        time_entries_deleted = record_to_delete.to_dict()
    else:
        time_entries_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"time_entries_deleted": time_entries_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """0aN2Etb4yU-PYbwxFkA1rgrWqC5vEg-p5hRvviEWALg=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res
