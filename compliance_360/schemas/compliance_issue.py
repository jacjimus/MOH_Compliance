<<<<<<< HEAD
from pydantic import BaseModel, Field, field_validator
from typing import Optional, Union
from datetime import date

class ComplianceIssue(BaseModel):
    id:str
    date:str
    facility_name:str

    @field_validator("date", mode="before")
    def convert(cls, v):
        if isinstance(v, date):
            return v.isoformat()
        return str(v)
class ComplianceIssues(BaseModel):
    id:str
    date:str
    facility_name:str
    issue_description:str
    issue_status:Optional[str]
    resolution_note:Optional[str]

    @field_validator("date", mode="before")
    def convert(cls, v):
        if isinstance(v, date):
            return v.isoformat()
        return str(v)
=======
from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import date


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
	resolution_note: str

	@field_validator("date", mode="before")
	def convert(cls, v):
		if isinstance(v, date):
			return v.isoformat()
		return str(v)
>>>>>>> ebc7de7 (feat: work in progress)
