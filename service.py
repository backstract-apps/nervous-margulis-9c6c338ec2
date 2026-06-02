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


async def get_workout_sessions(
    request: Request,
    db: Session,
):

    query = db.query(models.WorkoutSessions)

    workout_sessions_all = query.all()
    workout_sessions_all = (
        [new_data.to_dict() for new_data in workout_sessions_all]
        if workout_sessions_all
        else workout_sessions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"workout_sessions_all": workout_sessions_all},
    }
    return res


async def get_routine_exercises(
    request: Request,
    db: Session,
):

    query = db.query(models.RoutineExercises)

    routine_exercises_all = query.all()
    routine_exercises_all = (
        [new_data.to_dict() for new_data in routine_exercises_all]
        if routine_exercises_all
        else routine_exercises_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"routine_exercises_all": routine_exercises_all},
    }
    return res


async def get_session_sets(
    request: Request,
    db: Session,
):

    query = db.query(models.SessionSets)

    session_sets_all = query.all()
    session_sets_all = (
        [new_data.to_dict() for new_data in session_sets_all]
        if session_sets_all
        else session_sets_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_sets_all": session_sets_all},
    }
    return res


async def get_user_settings(
    request: Request,
    db: Session,
):

    query = db.query(models.UserSettings)

    user_settings_all = query.all()
    user_settings_all = (
        [new_data.to_dict() for new_data in user_settings_all]
        if user_settings_all
        else user_settings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_settings_all": user_settings_all},
    }
    return res


async def get_routines(
    request: Request,
    db: Session,
):

    query = db.query(models.Routines)

    routines_all = query.all()
    routines_all = (
        [new_data.to_dict() for new_data in routines_all]
        if routines_all
        else routines_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"routines_all": routines_all},
    }
    return res


async def get_routines_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Routines)
    query = query.filter(and_(models.Routines.id == id))

    routines_one = query.first()

    routines_one = (
        (
            routines_one.to_dict()
            if hasattr(routines_one, "to_dict")
            else vars(routines_one)
        )
        if routines_one
        else routines_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"routines_one": routines_one},
    }
    return res


async def post_routines(
    request: Request,
    db: Session,
    raw_data: schemas.PostRoutines,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "user_id": user_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_routines = models.Routines(**record_to_be_added)
    db.add(new_routines)
    db.commit()
    db.refresh(new_routines)
    routines_inserted_record = new_routines.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"routines_inserted_record": routines_inserted_record},
    }
    return res


async def put_routines_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRoutinesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Routines)
    query = query.filter(and_(models.Routines.id == id))
    routines_edited_record = query.first()

    if routines_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(routines_edited_record, key, value)

        db.commit()

        db.refresh(routines_edited_record)

        routines_edited_record = (
            routines_edited_record.to_dict()
            if hasattr(routines_edited_record, "to_dict")
            else vars(routines_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"routines_edited_record": routines_edited_record},
    }
    return res


async def get_exercises(
    request: Request,
    db: Session,
):

    query = db.query(models.Exercises)

    exercises_all = query.all()
    exercises_all = (
        [new_data.to_dict() for new_data in exercises_all]
        if exercises_all
        else exercises_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"exercises_all": exercises_all},
    }
    return res


async def get_exercises_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Exercises)
    query = query.filter(and_(models.Exercises.id == id))

    exercises_one = query.first()

    exercises_one = (
        (
            exercises_one.to_dict()
            if hasattr(exercises_one, "to_dict")
            else vars(exercises_one)
        )
        if exercises_one
        else exercises_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"exercises_one": exercises_one},
    }
    return res


async def post_exercises(
    request: Request,
    db: Session,
    raw_data: schemas.PostExercises,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    muscle_group: str = raw_data.muscle_group
    is_custom: Union[int, float] = raw_data.is_custom
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "user_id": user_id,
        "is_custom": is_custom,
        "muscle_group": muscle_group,
        "created_at_dt": created_at_dt,
    }
    new_exercises = models.Exercises(**record_to_be_added)
    db.add(new_exercises)
    db.commit()
    db.refresh(new_exercises)
    exercises_inserted_record = new_exercises.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"exercises_inserted_record": exercises_inserted_record},
    }
    return res


async def put_exercises_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutExercisesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    muscle_group: str = raw_data.muscle_group
    is_custom: Union[int, float] = raw_data.is_custom
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Exercises)
    query = query.filter(and_(models.Exercises.id == id))
    exercises_edited_record = query.first()

    if exercises_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "user_id": user_id,
            "is_custom": is_custom,
            "muscle_group": muscle_group,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(exercises_edited_record, key, value)

        db.commit()

        db.refresh(exercises_edited_record)

        exercises_edited_record = (
            exercises_edited_record.to_dict()
            if hasattr(exercises_edited_record, "to_dict")
            else vars(exercises_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"exercises_edited_record": exercises_edited_record},
    }
    return res


async def delete_exercises_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Exercises)
    query = query.filter(and_(models.Exercises.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        exercises_deleted = record_to_delete.to_dict()
    else:
        exercises_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"exercises_deleted": exercises_deleted},
    }
    return res


async def get_routine_exercises_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RoutineExercises)
    query = query.filter(and_(models.RoutineExercises.id == id))

    routine_exercises_one = query.first()

    routine_exercises_one = (
        (
            routine_exercises_one.to_dict()
            if hasattr(routine_exercises_one, "to_dict")
            else vars(routine_exercises_one)
        )
        if routine_exercises_one
        else routine_exercises_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"routine_exercises_one": routine_exercises_one},
    }
    return res


async def get_session_sets_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SessionSets)
    query = query.filter(and_(models.SessionSets.id == id))

    session_sets_one = query.first()

    session_sets_one = (
        (
            session_sets_one.to_dict()
            if hasattr(session_sets_one, "to_dict")
            else vars(session_sets_one)
        )
        if session_sets_one
        else session_sets_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_sets_one": session_sets_one},
    }
    return res


async def get_workout_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WorkoutSessions)
    query = query.filter(and_(models.WorkoutSessions.id == id))

    workout_sessions_one = query.first()

    workout_sessions_one = (
        (
            workout_sessions_one.to_dict()
            if hasattr(workout_sessions_one, "to_dict")
            else vars(workout_sessions_one)
        )
        if workout_sessions_one
        else workout_sessions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"workout_sessions_one": workout_sessions_one},
    }
    return res


async def get_user_settings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserSettings)
    query = query.filter(and_(models.UserSettings.id == id))

    user_settings_one = query.first()

    user_settings_one = (
        (
            user_settings_one.to_dict()
            if hasattr(user_settings_one, "to_dict")
            else vars(user_settings_one)
        )
        if user_settings_one
        else user_settings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_settings_one": user_settings_one},
    }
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


async def post_session_sets(
    request: Request,
    db: Session,
    raw_data: schemas.PostSessionSets,
):
    session_id: Union[int, float] = raw_data.session_id
    exercise_id: Union[int, float] = raw_data.exercise_id
    set_number: Union[int, float] = raw_data.set_number
    weight: float = raw_data.weight
    reps: Union[int, float] = raw_data.reps
    unit: str = raw_data.unit
    rpe: float = raw_data.rpe
    is_pr: Union[int, float] = raw_data.is_pr
    logged_at_dt: str = convert_to_datetime(raw_data.logged_at_dt)

    record_to_be_added = {
        "rpe": rpe,
        "reps": reps,
        "unit": unit,
        "is_pr": is_pr,
        "weight": weight,
        "session_id": session_id,
        "set_number": set_number,
        "exercise_id": exercise_id,
        "logged_at_dt": logged_at_dt,
    }
    new_session_sets = models.SessionSets(**record_to_be_added)
    db.add(new_session_sets)
    db.commit()
    db.refresh(new_session_sets)
    session_sets_inserted_record = new_session_sets.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_sets_inserted_record": session_sets_inserted_record},
    }
    return res


async def put_session_sets_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSessionSetsId,
):
    id: str = raw_data.id
    session_id: Union[int, float] = raw_data.session_id
    exercise_id: Union[int, float] = raw_data.exercise_id
    set_number: Union[int, float] = raw_data.set_number
    weight: float = raw_data.weight
    reps: Union[int, float] = raw_data.reps
    unit: str = raw_data.unit
    rpe: float = raw_data.rpe
    is_pr: Union[int, float] = raw_data.is_pr
    logged_at_dt: str = convert_to_datetime(raw_data.logged_at_dt)

    query = db.query(models.SessionSets)
    query = query.filter(and_(models.SessionSets.id == id))
    session_sets_edited_record = query.first()

    if session_sets_edited_record:
        for key, value in {
            "id": id,
            "rpe": rpe,
            "reps": reps,
            "unit": unit,
            "is_pr": is_pr,
            "weight": weight,
            "session_id": session_id,
            "set_number": set_number,
            "exercise_id": exercise_id,
            "logged_at_dt": logged_at_dt,
        }.items():
            setattr(session_sets_edited_record, key, value)

        db.commit()

        db.refresh(session_sets_edited_record)

        session_sets_edited_record = (
            session_sets_edited_record.to_dict()
            if hasattr(session_sets_edited_record, "to_dict")
            else vars(session_sets_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_sets_edited_record": session_sets_edited_record},
    }
    return res


async def delete_session_sets_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SessionSets)
    query = query.filter(and_(models.SessionSets.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        session_sets_deleted = record_to_delete.to_dict()
    else:
        session_sets_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_sets_deleted": session_sets_deleted},
    }
    return res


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

    secret_key = """rct5KBxurjGlhCglUU3b5s1vXnG_w_g9tojxzeOJo1c="""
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


async def post_workout_sessions(
    request: Request,
    db: Session,
    raw_data: schemas.PostWorkoutSessions,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)

    record_to_be_added = {
        "name": name,
        "status": status,
        "user_id": user_id,
        "created_at_dt": created_at_dt,
        "completed_at_dt": completed_at_dt,
    }
    new_workout_sessions = models.WorkoutSessions(**record_to_be_added)
    db.add(new_workout_sessions)
    db.commit()
    db.refresh(new_workout_sessions)
    workout_sessions_inserted_record = new_workout_sessions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"workout_sessions_inserted_record": workout_sessions_inserted_record},
    }
    return res


async def put_workout_sessions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutWorkoutSessionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)

    query = db.query(models.WorkoutSessions)
    query = query.filter(and_(models.WorkoutSessions.id == id))
    workout_sessions_edited_record = query.first()

    if workout_sessions_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "status": status,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
            "completed_at_dt": completed_at_dt,
        }.items():
            setattr(workout_sessions_edited_record, key, value)

        db.commit()

        db.refresh(workout_sessions_edited_record)

        workout_sessions_edited_record = (
            workout_sessions_edited_record.to_dict()
            if hasattr(workout_sessions_edited_record, "to_dict")
            else vars(workout_sessions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"workout_sessions_edited_record": workout_sessions_edited_record},
    }
    return res


async def delete_workout_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WorkoutSessions)
    query = query.filter(and_(models.WorkoutSessions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        workout_sessions_deleted = record_to_delete.to_dict()
    else:
        workout_sessions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"workout_sessions_deleted": workout_sessions_deleted},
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

    secret_key = """rct5KBxurjGlhCglUU3b5s1vXnG_w_g9tojxzeOJo1c="""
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


async def post_user_settings(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserSettings,
):
    user_id: Union[int, float] = raw_data.user_id
    weight_unit: str = raw_data.weight_unit
    rest_timer_seconds: Union[int, float] = raw_data.rest_timer_seconds
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "weight_unit": weight_unit,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "rest_timer_seconds": rest_timer_seconds,
    }
    new_user_settings = models.UserSettings(**record_to_be_added)
    db.add(new_user_settings)
    db.commit()
    db.refresh(new_user_settings)
    user_settings_inserted_record = new_user_settings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_settings_inserted_record": user_settings_inserted_record},
    }
    return res


async def put_user_settings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserSettingsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    weight_unit: str = raw_data.weight_unit
    rest_timer_seconds: Union[int, float] = raw_data.rest_timer_seconds
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserSettings)
    query = query.filter(and_(models.UserSettings.id == id))
    user_settings_edited_record = query.first()

    if user_settings_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "weight_unit": weight_unit,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "rest_timer_seconds": rest_timer_seconds,
        }.items():
            setattr(user_settings_edited_record, key, value)

        db.commit()

        db.refresh(user_settings_edited_record)

        user_settings_edited_record = (
            user_settings_edited_record.to_dict()
            if hasattr(user_settings_edited_record, "to_dict")
            else vars(user_settings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_settings_edited_record": user_settings_edited_record},
    }
    return res


async def delete_user_settings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserSettings)
    query = query.filter(and_(models.UserSettings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_settings_deleted = record_to_delete.to_dict()
    else:
        user_settings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_settings_deleted": user_settings_deleted},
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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJjMmVtcW9vamtvQG96c2FpcC5jb20iLCAidXNlcl9pZCI6ICJjZTZjZDViZjFhZWE0ZWM3ODY5ODZmMWZlN2NlYmY1ZCIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICJjZTZjZDViZjFhZWE0ZWM3ODY5ODZmMWZlN2NlYmY1ZCIsICJzaWdudXBfcXVlc3Rpb24iOiAwLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4MTAwMjk0NSwgImV4cGlyeV90aW1lIjogMTc4MTAwMjk0NX1ckTboLD4a0RyrOEYljTejK3EboBAwxrKzBpM5x-ar1vFnh4R5166R_3TMGIyhkMH37vLX-Z9J6zy5YaSIUu0J",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_cd50452e1e3340d88ddf5cc3a53fb5e1",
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


async def post_routine_exercises(
    request: Request,
    db: Session,
    raw_data: schemas.PostRoutineExercises,
):
    routine_id: Union[int, float] = raw_data.routine_id
    exercise_id: Union[int, float] = raw_data.exercise_id
    sort_order: Union[int, float] = raw_data.sort_order
    target_sets: Union[int, float] = raw_data.target_sets
    target_reps: Union[int, float] = raw_data.target_reps
    target_weight: float = raw_data.target_weight

    record_to_be_added = {
        "routine_id": routine_id,
        "sort_order": sort_order,
        "exercise_id": exercise_id,
        "target_reps": target_reps,
        "target_sets": target_sets,
        "target_weight": target_weight,
    }
    new_routine_exercises = models.RoutineExercises(**record_to_be_added)
    db.add(new_routine_exercises)
    db.commit()
    db.refresh(new_routine_exercises)
    routine_exercises_inserted_record = new_routine_exercises.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "routine_exercises_inserted_record": routine_exercises_inserted_record
        },
    }
    return res


async def put_routine_exercises_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRoutineExercisesId,
):
    id: str = raw_data.id
    routine_id: Union[int, float] = raw_data.routine_id
    exercise_id: Union[int, float] = raw_data.exercise_id
    sort_order: Union[int, float] = raw_data.sort_order
    target_sets: Union[int, float] = raw_data.target_sets
    target_reps: Union[int, float] = raw_data.target_reps
    target_weight: float = raw_data.target_weight

    query = db.query(models.RoutineExercises)
    query = query.filter(and_(models.RoutineExercises.id == id))
    routine_exercises_edited_record = query.first()

    if routine_exercises_edited_record:
        for key, value in {
            "id": id,
            "routine_id": routine_id,
            "sort_order": sort_order,
            "exercise_id": exercise_id,
            "target_reps": target_reps,
            "target_sets": target_sets,
            "target_weight": target_weight,
        }.items():
            setattr(routine_exercises_edited_record, key, value)

        db.commit()

        db.refresh(routine_exercises_edited_record)

        routine_exercises_edited_record = (
            routine_exercises_edited_record.to_dict()
            if hasattr(routine_exercises_edited_record, "to_dict")
            else vars(routine_exercises_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"routine_exercises_edited_record": routine_exercises_edited_record},
    }
    return res


async def delete_routine_exercises_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RoutineExercises)
    query = query.filter(and_(models.RoutineExercises.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        routine_exercises_deleted = record_to_delete.to_dict()
    else:
        routine_exercises_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"routine_exercises_deleted": routine_exercises_deleted},
    }
    return res


async def delete_routines_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Routines)
    query = query.filter(and_(models.Routines.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        routines_deleted = record_to_delete.to_dict()
    else:
        routines_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"routines_deleted": routines_deleted},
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
            """rct5KBxurjGlhCglUU3b5s1vXnG_w_g9tojxzeOJo1c=""",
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
