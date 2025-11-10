from datetime import date, datetime

from pydantic import BaseModel, field_validator

from compliance_360.schemas.license_record import LicenseRecord


class ProfessionalLicense(LicenseRecord):
	identification_type: str | None
	identification_number: str | None
	date_of_issuance: str | None
	date_of_expiry: str | None

	@field_validator("date_of_expiry", "date_of_issuance", mode="before")
	def convert_date(cls, value: str | None) -> str | None:
		if isinstance(value, (date, datetime)):
			return value.isoformat()
		return value


class ProfessionalLicenseDetail(ProfessionalLicense):
	pass
