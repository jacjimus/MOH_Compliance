from pydantic import BaseModel, Field
from datetime import datetime

class ActivityLog(BaseModel):
    id: str
    document: str
    modifier:str
    creation_dt: datetime
    modified_dt: datetime

class UserActivityLog(BaseModel):
    ip:str
    operation:str
    status: str
    subject: str
    user: str