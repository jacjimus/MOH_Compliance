from typing import Optional, TypedDict

from pydantic import BaseModel, Field


class ConfigSettings(BaseModel):
	id: str
	non_compliance_type: str | None = Field(default=None)
	associated_fee: float | None = Field(default=None)


class ComplianceIssueStatus(BaseModel):
	id: str
	status: str | None = Field(default=None)


class LicenseStatus(BaseModel):
	id: str
	status: str | None = Field(default=None)


class CategoryOfPractise(BaseModel):
	id: str
	category: str | None = Field(default=None)


class LicenseAction(TypedDict):
	id: str
	action: str | None


class NotificationType(TypedDict):
	id: str
	type: str | None


class NotificationChannel(TypedDict):
	id: str
	channel: str | None
