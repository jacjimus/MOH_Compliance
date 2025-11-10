from datetime import date
from typing import Any, TypedDict

from pydantic import field_validator

from .license_record import LicenseRecord


class ProfessionalAffiliation(TypedDict):
	facility_name: str
	facility_type: str
	keph_level: str
	start_date: str


class HealthProfessional(TypedDict):
	full_name: str | None
	license_number: str | None
	identification_type: str | None
	identification_number: str | None
	registration_number: str | None
	license_type: str | None
	affiliations: Any | None
	status: str | None
	# is_archived: bool


class HealthProfessionalDetail(HealthProfessional):
	email: str | None
	phone: str | None
	address: str | None
	country: str | None
	nationality: str | None
	county: str | None
	registration_number: str | None
	category_of_practice: str | None
	institute_of_graduation: str | None
	category_of_practice: str | None
	degree: str | None
	place_of_practice: str | None
	licenses: list[LicenseRecord]
	active: bool
	# date_of_birth: str

	# @field_validator("date_of_birth", mode="before")
	# def convert(cls, v):
	# 	if isinstance(v, date):
	# 		return v.isoformat()
	# 	return str(v)
