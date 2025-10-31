from pydantic import field_validator
from typing import List, Optional, TypedDict, Dict, Any
from datetime import date
from .license_record import LicenseRecord

class ProfessionalAffiliation(TypedDict):
	facility_name: str
	facility_type: str
	keph_level: str
	start_date: str

class HealthProfessional(TypedDict):
	full_name: Optional[str]
	license_number: Optional[str]
	identification_type: Optional[str]
	identification_number: Optional[str]
	registration_number: Optional[str]
	license_type: Optional[str]
	affiliations: Optional[Any]
	status: Optional[str]
	# is_archived: bool


class HealthProfessionalDetail(HealthProfessional):
	email: Optional[str]
	phone: Optional[str]
	address: Optional[str]
	country: Optional[str]
	nationality: Optional[str]
	county: Optional[str]
	registration_number: Optional[str]
	category_of_practice: Optional[str]
	institute_of_graduation: Optional[str]
	category_of_practice: Optional[str]
	degree: Optional[str]
	place_of_practice: Optional[str]
	licenses: List[LicenseRecord]
	active: bool
	# date_of_birth: str

	# @field_validator("date_of_birth", mode="before")
	# def convert(cls, v):
	# 	if isinstance(v, date):
	# 		return v.isoformat()
	# 	return str(v)
