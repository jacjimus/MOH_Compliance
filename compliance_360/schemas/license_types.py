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


class ProfessionalLicenseTypeResponse(TypedDict):
	name: str
	description: str
	applicable_cadres: list[str] | None
	qualifications_required: str | None
	minimum_cpd_credits: int | None
	duration: str | None
	duration_type: str | None
	license_fees: float | None
	renewable: bool
	is_archived: bool
