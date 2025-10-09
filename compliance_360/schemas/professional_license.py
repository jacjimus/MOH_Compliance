from pydantic import BaseModel, field_validator
from typing import List, Optional
from datetime import date


# class LicenseRecords(BaseModel):
# 	# license_reference: str
# 	payment_status: str
# 	license_type: str
# 	professional_license_status: str
# 	facility_license_status: str
# 	is_active: bool


class LicenseRecord(BaseModel):
	license_reference: str
	payment_status: str
	license_type: str
	professional_license_status: Optional[str]
	facility_license_status: Optional[str]


class ProfessionalLicense(BaseModel):
	license_number: str
	identification_number: str
	identification_type: str


class ProfessionalLicenseDetail(ProfessionalLicense):
	first_name: str
	middle_name: str
	last_name: str
	date_of_birth: str
	gender: str
	licenses: List[LicenseRecord]

	@field_validator("date_of_birth", mode="before")
	def convert(cls, v):
		if isinstance(v, date):
			return v.isoformat()
		return str(v)
