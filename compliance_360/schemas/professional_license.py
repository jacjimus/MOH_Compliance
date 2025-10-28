from pydantic import field_validator
from typing import List, Optional, TypedDict
from datetime import date
from .license_record import LicenseRecord


class ProfessionalLicense(TypedDict):
	full_name: Optional[str]
	license_number: Optional[str]
	identification_number: Optional[str]
	license_type: Optional[str]
	affiliations: Optional[str]
	status: Optional[str]
	is_archived: bool


class ProfessionalLicenseDetail(ProfessionalLicense):
	email: Optional[str]
	phone: Optional[str]
	country: Optional[str]
	nationality: Optional[str]
	county: Optional[str]
	registration_number: Optional[str]
	category_of_practice: Optional[str]
	level_of_education: Optional[str]
	place_of_practice: Optional[str]
	licenses: List[LicenseRecord]
	# date_of_birth: str

	# @field_validator("date_of_birth", mode="before")
	# def convert(cls, v):
	# 	if isinstance(v, date):
	# 		return v.isoformat()
	# 	return str(v)
