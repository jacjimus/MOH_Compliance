from pydantic import BaseModel, field_validator
from typing import List
from datetime import date


class LicenseRecords(BaseModel):
	license_reference: str
	payment_status: str
	license_type: str
	professional_license_status: str
	facility_license_status: str
	is_active: bool


class LicenseRecord(BaseModel):
	license_reference: LicenseRecords
	payment_status: str
	license_type: str
	professional_license_status: str
	facility_license_status: str


class ProfessionalLicense(BaseModel):
	license_number: str
	identification_number: str
	identification_type: str


class ProfessionalLicenses(BaseModel):
	license_number: str
	identification_number: str
	identification_type: str
	first_name: str
	middle_name: str
	last_name: str
	date_of_birth: str
	gender: str
	licenses: List[LicenseRecord]

	@field_validator("date", mode="before")
	def convert(cls, v):
		if isinstance(v, date):
			return v.isoformat()
		return str(v)
