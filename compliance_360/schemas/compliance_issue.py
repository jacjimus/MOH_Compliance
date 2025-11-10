from datetime import date, datetime
from enum import Enum
from typing import Optional, Union

from pydantic import BaseModel, Field, field_validator


class TrailLog(BaseModel):
	created_by: str
	created_on: str | datetime | None = Field(default=None)
	modified_by: str | None = Field(default=None)
	modified_on: str | datetime | None = Field(default=None)

	@field_validator("created_on", "modified_on", mode="before")
	def convert_datetime(cls, v):
		if isinstance(v, datetime | date):
			return v.isoformat()
		return str(v) if v is not None else None


class ComplianceIssueMax(BaseModel):
	id: str
	reported_date: str | None = Field(default=None)
	issue_description: str | None = Field(default=None)
	issue_type: str | None = Field(default=None)
	issue_status: str | None = Field(default=None)
	resolution_note: str | None = Field(default=None)
	non_compliance_type: str | None = Field(default=None)
	notification_channel: str | None = Field(default=None)
	action: str | None = Field(default=None)
	penalty: float | int | str | None = Field(default=None)
	facility_id: str | None = Field(default=None)
	facility_name: str | None = Field(default=None)

	# Additional Details
	facility_classification: str | None = Field(default=None)
	facility_type: str | None = Field(default=None)
	facility_category: str | None = Field(default=None)
	facility_code: str | None = Field(default=None)
	registration_number: str | None = Field(default=None)
	owner: str | None = Field(default=None)
	telephone_number: str | None = Field(default=None)
	official_email: str | None = Field(default=None)
	physical_address: str | None = Field(default=None)
	county: str | None = Field(default=None)
	sub_county: str | None = Field(default=None)
	ward: str | None = Field(default=None)
	constituency: str | None = Field(default=None)

	logs: TrailLog

	@field_validator("reported_date", mode="before")
	def convert(cls, v):
		if isinstance(v, date):
			return v.isoformat()
		return str(v)


class ComplianceIssue(BaseModel):
	id: str
	reported_date: str | None = Field(default=None)
	issue_description: str | None = Field(default=None)
	issue_status: str | None = Field(default=None)
	resolution_note: str | None = Field(default=None)
	facility_id: str | None = Field(default=None)
	facility_name: str | None = Field(default=None)

	@field_validator("reported_date", mode="before")
	def convert(cls, v):
		if isinstance(v, date):
			return v.isoformat()
		return str(v)


class SortingIssuesCriteria(str, Enum):
	asc = "asc"
	desc = "desc"
	recent = "recent"


class ComplianceIssueSort(BaseModel):
	sort_criteria: SortingIssuesCriteria = SortingIssuesCriteria.desc

	def _to_dict(self):
		return self.model_dump()
