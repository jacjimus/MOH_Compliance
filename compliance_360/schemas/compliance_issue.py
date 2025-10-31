from pydantic import BaseModel, Field, field_validator
from typing import Optional, Union
from datetime import date, datetime
from enum import Enum

class TrailLog(BaseModel):
	created_by:str
	created_on: Optional[Union[str, datetime]] = Field(default = None)
	modified_by: Optional[str] = Field(default = None)
	modified_on: Optional[Union[str, datetime]] = Field(default = None)

	@field_validator("created_on", "modified_on", mode="before")
	def convert_datetime(cls, v):
		if isinstance(v, (datetime, date)):
			return v.isoformat()
		return str(v) if v is not None else None

class ComplianceIssueMax(BaseModel):
	id: str
	reported_date: Optional[str] = Field(default = None)
	issue_description: Optional[str] = Field(default = None)
	issue_type: Optional[str] = Field(default = None)
	issue_status: Optional[str] = Field(default = None)
	resolution_note: Optional[str] = Field(default = None)
	non_compliance_type: Optional[str] = Field(default = None)
	notification_channel: Optional[str] = Field(default = None)
	action: Optional[str] = Field(default = None)
	penalty: Optional[Union[float, int, str]] = Field(default = None)
	facility_id: Optional[str] = Field(default = None)
	facility_name:Optional[str] = Field(default = None)

	# Additional Details
	facility_classification: Optional[str] = Field(default = None)
	facility_type: Optional[str] = Field(default = None)
	facility_category: Optional[str] = Field(default = None)
	facility_code: Optional[str] = Field(default = None)
	registration_number: Optional[str] = Field(default = None)
	owner: Optional[str] = Field(default = None)
	telephone_number: Optional[str] = Field(default = None)
	official_email: Optional[str] = Field(default = None)
	physical_address: Optional[str] = Field(default = None)
	county: Optional[str] = Field(default = None)
	sub_county: Optional[str] = Field(default = None)
	ward: Optional[str] = Field(default = None)
	constituency: Optional[str] = Field(default = None)

	logs: TrailLog

	@field_validator("reported_date", mode="before")
	def convert(cls, v):
		if isinstance(v, date):
			return v.isoformat()
		return str(v)

class ComplianceIssue(BaseModel):
	id: str
	reported_date: Optional[str] = Field(default = None)
	issue_description: Optional[str] = Field(default = None)
	issue_status: Optional[str] = Field(default = None)
	resolution_note: Optional[str] = Field(default = None)
	facility_id: Optional[str] = Field(default = None)
	facility_name:Optional[str] = Field(default = None)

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
