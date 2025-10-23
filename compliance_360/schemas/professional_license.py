from pydantic import field_validator
from typing import List, Optional, TypedDict
from datetime import date
from .license_record import LicenseRecord


class ProfessionalLicense(TypedDict):
	license_number: str
	identification_number: str
	license_type: str
	payment_status: str
	status: str # license_status
	is_archived: bool


class ProfessionalLicenseDetail(ProfessionalLicense):
	first_name: str
	middle_name: Optional[str] = None
	last_name: str
	date_of_birth: str
	gender: str
	licenses: List[LicenseRecord]

	@field_validator("date_of_birth", mode="before")
	def convert(cls, v):
		if isinstance(v, date):
			return v.isoformat()
		return str(v)
