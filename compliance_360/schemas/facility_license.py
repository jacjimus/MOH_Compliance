from datetime import date, datetime
from typing import TypedDict

from pydantic import BaseModel, Field, field_validator

from compliance_360.schemas.license_record import LicenseRecord


class FacilityLicense(BaseModel):
	license_number: str | None = Field(default=None)
	registration_number: str | None = Field(default=None)
	category: str | None = Field(default=None)
	owner: str | None = Field(default=None)
	facility_type: str | None = Field(default=None)
	license_type: str | None = Field(default=None)
	date_of_issuance: str | None = Field(default=None)
	date_of_expiry: str | None = Field(default=None)
	payment_status: str | None = Field(default=None)
	status: str | None = Field(default=None)
	is_archived: bool

	@field_validator("date_of_expiry", "date_of_issuance", mode="before")
	def convert_date(cls, value: str | None) -> str | None:
		if isinstance(value, (date, datetime)):
			return value.isoformat()
		return value


class FacilityLicenseDetail(FacilityLicense):
	facility_registration_number: str | None = Field(default=None)
