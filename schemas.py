from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class ProjectTasks(BaseModel):
    project_id: int
    name: str
    description: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadProjectTasks(BaseModel):
    project_id: int
    name: str
    description: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Projects(BaseModel):
    name: str
    description: Optional[str]=None
    client_name: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadProjects(BaseModel):
    name: str
    description: Optional[str]=None
    client_name: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class TimeEntries(BaseModel):
    timesheet_id: int
    project_id: int
    task_id: Optional[Union[int, float]]=None
    entry_date_dt: Any
    hours_worked: float
    notes: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadTimeEntries(BaseModel):
    timesheet_id: int
    project_id: int
    task_id: Optional[Union[int, float]]=None
    entry_date_dt: Any
    hours_worked: float
    notes: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Timesheets(BaseModel):
    user_id: int
    week_start_date_dt: Any
    week_end_date_dt: Any
    status: Optional[str]=None
    reviewer_id: Optional[Union[int, float]]=None
    reviewer_comment: Optional[str]=None
    submitted_at_dt: Optional[Any]=None
    reviewed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadTimesheets(BaseModel):
    user_id: int
    week_start_date_dt: Any
    week_end_date_dt: Any
    status: Optional[str]=None
    reviewer_id: Optional[Union[int, float]]=None
    reviewer_comment: Optional[str]=None
    submitted_at_dt: Optional[Any]=None
    reviewed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserProfiles(BaseModel):
    user_id: int
    full_name: Optional[str]=None
    role: str
    department: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadUserProfiles(BaseModel):
    user_id: int
    full_name: Optional[str]=None
    role: str
    department: Optional[str]=None
    created_at_dt: Optional[Any]=None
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




class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostTimeEntries(BaseModel):
    timesheet_id: int = Field(...)
    project_id: int = Field(...)
    task_id: Optional[int]=None
    entry_date_dt: str = Field(..., max_length=100)
    hours_worked: Any = Field(...)
    notes: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserProfiles(BaseModel):
    user_id: int = Field(...)
    full_name: Optional[str]=None
    role: str = Field(..., max_length=20)
    department: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    full_name: Optional[str]=None
    role: str = Field(..., max_length=20)
    department: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProjects(BaseModel):
    name: str = Field(..., max_length=100)
    description: Optional[str]=None
    client_name: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProjectsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    description: Optional[str]=None
    client_name: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostTimesheets(BaseModel):
    user_id: Union[int, float] = Field(...)
    week_start_date_dt: str = Field(..., max_length=100)
    week_end_date_dt: str = Field(..., max_length=100)
    status: Optional[str]=None
    reviewer_id: Optional[Union[int, float]]=None
    reviewer_comment: Optional[str]=None
    submitted_at_dt: Optional[str]=None
    reviewed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTimesheetsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    week_start_date_dt: str = Field(..., max_length=100)
    week_end_date_dt: str = Field(..., max_length=100)
    status: Optional[str]=None
    reviewer_id: Optional[Union[int, float]]=None
    reviewer_comment: Optional[str]=None
    submitted_at_dt: Optional[str]=None
    reviewed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProjectTasks(BaseModel):
    project_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=255)
    description: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProjectTasksId(BaseModel):
    id: str = Field(..., max_length=100)
    project_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=255)
    description: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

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



class PutTimeEntriesId(BaseModel):
    id: str = Field(..., max_length=100)
    timesheet_id: int = Field(...)
    project_id: int = Field(...)
    task_id: Optional[int]=None
    entry_date_dt: str = Field(..., max_length=100)
    hours_worked: Any = Field(...)
    notes: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetTimeEntriesIdQueryParams(BaseModel):
    """Query parameter validation for get_time_entries_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProjectTasksIdQueryParams(BaseModel):
    """Query parameter validation for get_project_tasks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProjectsIdQueryParams(BaseModel):
    """Query parameter validation for get_projects_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProjectsIdQueryParams(BaseModel):
    """Query parameter validation for delete_projects_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTimesheetsIdQueryParams(BaseModel):
    """Query parameter validation for get_timesheets_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTimesheetsIdQueryParams(BaseModel):
    """Query parameter validation for delete_timesheets_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProjectTasksIdQueryParams(BaseModel):
    """Query parameter validation for delete_project_tasks_id"""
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


class DeleteTimeEntriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_time_entries_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
