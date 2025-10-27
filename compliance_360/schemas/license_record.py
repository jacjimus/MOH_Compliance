from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from enum import Enum
from datetime import datetime, date

class LicenseRecord(BaseModel):
	license_id: str
	license_status: str
	payment_status: Optional[str] = Field(default=None)
	license_type: Optional[str] = Field(default = None)
	affiliations: Optional[List[Any]] = Field(default=None)
	category_of_practice: Optional[str] = Field(default=None)
	is_archived: bool = Field(default=False)
	comment: Optional[str] = Field(default=None)


class LicenseOwner(str, Enum):
	FACILITY = "Health Facility"
	PROFESSIONAL = "Health Professional"

class ProfessionalRecord(BaseModel):
	license_grouping: LicenseOwner
	licensing_body: str
	license_start: date
	license_end: date
	license_cost: float
	comments: Optional[str]
	category_of_practice: str
	license_type: str
	payment_status: str
	license_status: str
	professional_record_id: str
	license_reference:str

class HealthFacilityRecord(BaseModel):
	license_grouping: LicenseOwner
	licensing_body: str
	license_start: date
	license_end: date
	license_cost: float
	license_status: str
	payment_status: str
	comments: Optional[str]
	facility_record_id:str
	license_reference:str
