from typing import TypedDict


class ProfessionalLicenseType(TypedDict):
	license_name: str
	description: str
	cadres: str | None
	qualification: str | None
	minimum_points_required: int | None
	duration: str | None
	duration_type: str | None
	license_fees: float | None
	renewable: bool
	is_archived: bool


class ProfessionalLicenseTypeResponse(ProfessionalLicenseType):
	name: str
	applicable_cadres: list[str]
	qualifications_required: str | None
	minimum_cpd_credits: int


class FacilityLicenseType(TypedDict):
	license_name: str
	description: str
	facility_type: str | None
	services_provided: str | None
	keph_level: str | None
	duration: str | None
	duration_type: str | None
	license_fees: float | None
	renewable: bool
	is_archived: bool


class FacilityLicenseTypeResponse(TypedDict):
	services_provided: list[str]
