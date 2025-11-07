from pydantic import BaseModel, Field
from typing import Optional, TypedDict

class ConfigSettings(BaseModel):
    id: str
    non_compliance_type: Optional[str] = Field(default = None)
    associated_fee: Optional[float] = Field(default = None)

class ComplianceIssueStatus(BaseModel):
    id:str
    status: Optional[str] = Field(default = None)

class LicenseStatus(BaseModel):
    id:str
    status: Optional[str] = Field(default = None)

class CategoryOfPractise(BaseModel):
    id:str
    category: Optional[str] = Field(default = None)

class LicenseAction(TypedDict):
    id:str
    action: Optional[str]

class NotificationType(TypedDict):
    id:str
    type: Optional[str]

class NotificationChannel(TypedDict):
    id:str
    channel: Optional[str]
