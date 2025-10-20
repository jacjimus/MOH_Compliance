from pydantic import BaseModel, Field, field_validator
from typing import Optional, Union
from datetime import date
from enum import Enum

class ComplianceIssue(BaseModel):
	id: str
	date: str
	facility_name: str

	@field_validator("date", mode="before")
	def convert(cls, v):
		if isinstance(v, date):
			return v.isoformat()
		return str(v)

class ComplianceIssues(BaseModel):
	id: str
	date: str
	facility_name: str
	issue_description: str
	issue_status: Optional[str]
	resolution_note: Optional[str]

	@field_validator("date", mode="before")
	def convert(cls, v):
		if isinstance(v, date):
			return v.isoformat()
		return str(v)

class ComplianceIssue(BaseModel):
	id: str
	date: str
	facility_name: str

	@field_validator("date", mode="before")
	def convert(cls, v):
		if isinstance(v, date):
			return v.isoformat()
		return str(v)

class ComplianceIssues(BaseModel):
	id: str
	date: str
	facility_name: str
	issue_description: Optional[str] = Field(default = None) 
	issue_status: Optional[str]
	resolution_note: Optional[str] = Field(default = None)

	@field_validator("date", mode="before")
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