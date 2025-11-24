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


class ProfessionalCadre(TypedDict):
	id: str
	name: str


class ProfessionalLicenseTypeResponse(ProfessionalLicenseType):
	id: str
	name: str
	applicable_cadres: list[ProfessionalCadre]
	qualifications: str | None
	is_renewable: bool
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


class FacilityType(TypedDict):
	id: str
	name: str


class FacilityLevel(TypedDict):
	id: str
	name: str


class FacilityLicenseTypeResponse(TypedDict):
	id: str
	name: str
	description: str
	duration_type: str | None
	duration: str | None
	license_fees: float | None
	facility_type: FacilityType
	facility_level: FacilityLevel
	provided_services: list[str]
	is_renewable: bool
	is_archived: bool
