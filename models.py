from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class Exercises(Base):
    __tablename__ = "exercises"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    name = Column(String)
    muscle_group = Column(String)
    is_custom = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class RoutineExercises(Base):
    __tablename__ = "routine_exercises"

    id = Column(Integer, primary_key=True, autoincrement=True)
    routine_id = Column(Integer)
    exercise_id = Column(Integer)
    sort_order = Column(Integer)
    target_sets = Column(Integer, nullable=True)
    target_reps = Column(Integer, nullable=True)
    target_weight = Column(Float, nullable=True)


class Routines(Base):
    __tablename__ = "routines"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    name = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SessionSets(Base):
    __tablename__ = "session_sets"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(Integer)
    exercise_id = Column(Integer)
    set_number = Column(Integer)
    weight = Column(Float)
    reps = Column(Integer)
    unit = Column(String)
    rpe = Column(Float, nullable=True)
    is_pr = Column(Integer)
    logged_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserSettings(Base):
    __tablename__ = "user_settings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    weight_unit = Column(String)
    rest_timer_seconds = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class WorkoutSessions(Base):
    __tablename__ = "workout_sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    name = Column(String)
    status = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    completed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


