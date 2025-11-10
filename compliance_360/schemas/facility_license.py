# from pydantic import BaseModel
from typing import Any, TypedDict

from compliance_360.schemas.license_record import LicenseRecord


class FacilityLicense(TypedDict):
	facility_name: str | None
	facility_id: str | None
	license_number: str | None
	category: str | None
	owner: str | None
	facility_type: str | None
	payment_status: str | None
	status: str | None
	is_archived: bool


class FacilityLicenseDetail(TypedDict):  # Should inherit from FacilityLicense
	facility_licenses: list[Any] | str
