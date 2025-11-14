from typing import TypedDict


class ProfessionalLicenseType(TypedDict):
	license_name: str
	description: str
	cader: str | None
	qualification: str | None
	minimum_points_required: int | None
	duration: str | None
	duration_type: str | None
	renewable: bool
