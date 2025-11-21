from typing import TypedDict


class HealthFacilityType(TypedDict):
	facility_type_name: str
	description: str
	registration_fee: float | None
	annual_fee: float | None
	is_archived: int
