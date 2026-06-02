from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Exercises(BaseModel):
    user_id: Optional[Union[int, float]]=None
    name: str
    muscle_group: str
    is_custom: int
    created_at_dt: Optional[Any]=None


class ReadExercises(BaseModel):
    user_id: Optional[Union[int, float]]=None
    name: str
    muscle_group: str
    is_custom: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class RoutineExercises(BaseModel):
    routine_id: int
    exercise_id: int
    sort_order: int
    target_sets: Optional[Union[int, float]]=None
    target_reps: Optional[Union[int, float]]=None
    target_weight: Optional[float]=None


class ReadRoutineExercises(BaseModel):
    routine_id: int
    exercise_id: int
    sort_order: int
    target_sets: Optional[Union[int, float]]=None
    target_reps: Optional[Union[int, float]]=None
    target_weight: Optional[float]=None
    class Config:
        from_attributes = True


class Routines(BaseModel):
    user_id: int
    name: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadRoutines(BaseModel):
    user_id: int
    name: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SessionSets(BaseModel):
    session_id: int
    exercise_id: int
    set_number: int
    weight: float
    reps: int
    unit: str
    rpe: Optional[float]=None
    is_pr: int
    logged_at_dt: Optional[Any]=None


class ReadSessionSets(BaseModel):
    session_id: int
    exercise_id: int
    set_number: int
    weight: float
    reps: int
    unit: str
    rpe: Optional[float]=None
    is_pr: int
    logged_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserSettings(BaseModel):
    user_id: int
    weight_unit: str
    rest_timer_seconds: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadUserSettings(BaseModel):
    user_id: int
    weight_unit: str
    rest_timer_seconds: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class WorkoutSessions(BaseModel):
    user_id: int
    name: str
    status: str
    created_at_dt: Optional[Any]=None
    completed_at_dt: Optional[Any]=None


class ReadWorkoutSessions(BaseModel):
    user_id: int
    name: str
    status: str
    created_at_dt: Optional[Any]=None
    completed_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostRoutines(BaseModel):
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutRoutinesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostExercises(BaseModel):
    user_id: Optional[Union[int, float]]=None
    name: str = Field(..., max_length=100)
    muscle_group: str = Field(..., max_length=50)
    is_custom: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutExercisesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    name: str = Field(..., max_length=100)
    muscle_group: str = Field(..., max_length=50)
    is_custom: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSessionSets(BaseModel):
    session_id: Union[int, float] = Field(...)
    exercise_id: Union[int, float] = Field(...)
    set_number: Union[int, float] = Field(...)
    weight: Any = Field(...)
    reps: Union[int, float] = Field(...)
    unit: str = Field(..., max_length=3)
    rpe: Optional[Any]=None
    is_pr: Union[int, float] = Field(...)
    logged_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSessionSetsId(BaseModel):
    id: str = Field(..., max_length=100)
    session_id: Union[int, float] = Field(...)
    exercise_id: Union[int, float] = Field(...)
    set_number: Union[int, float] = Field(...)
    weight: Any = Field(...)
    reps: Union[int, float] = Field(...)
    unit: str = Field(..., max_length=3)
    rpe: Optional[Any]=None
    is_pr: Union[int, float] = Field(...)
    logged_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostWorkoutSessions(BaseModel):
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    status: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None
    completed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutWorkoutSessionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    status: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None
    completed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserSettings(BaseModel):
    user_id: Union[int, float] = Field(...)
    weight_unit: str = Field(..., max_length=3)
    rest_timer_seconds: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserSettingsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    weight_unit: str = Field(..., max_length=3)
    rest_timer_seconds: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostRoutineExercises(BaseModel):
    routine_id: Union[int, float] = Field(...)
    exercise_id: Union[int, float] = Field(...)
    sort_order: Union[int, float] = Field(...)
    target_sets: Optional[Union[int, float]]=None
    target_reps: Optional[Union[int, float]]=None
    target_weight: Optional[Any]=None

    class Config:
        from_attributes = True



class PutRoutineExercisesId(BaseModel):
    id: str = Field(..., max_length=100)
    routine_id: Union[int, float] = Field(...)
    exercise_id: Union[int, float] = Field(...)
    sort_order: Union[int, float] = Field(...)
    target_sets: Optional[Union[int, float]]=None
    target_reps: Optional[Union[int, float]]=None
    target_weight: Optional[Any]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetRoutinesIdQueryParams(BaseModel):
    """Query parameter validation for get_routines_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetExercisesIdQueryParams(BaseModel):
    """Query parameter validation for get_exercises_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteExercisesIdQueryParams(BaseModel):
    """Query parameter validation for delete_exercises_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetRoutineExercisesIdQueryParams(BaseModel):
    """Query parameter validation for get_routine_exercises_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSessionSetsIdQueryParams(BaseModel):
    """Query parameter validation for get_session_sets_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetWorkoutSessionsIdQueryParams(BaseModel):
    """Query parameter validation for get_workout_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserSettingsIdQueryParams(BaseModel):
    """Query parameter validation for get_user_settings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSessionSetsIdQueryParams(BaseModel):
    """Query parameter validation for delete_session_sets_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteWorkoutSessionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_workout_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserSettingsIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_settings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRoutineExercisesIdQueryParams(BaseModel):
    """Query parameter validation for delete_routine_exercises_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRoutinesIdQueryParams(BaseModel):
    """Query parameter validation for delete_routines_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
