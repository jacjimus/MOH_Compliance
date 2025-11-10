from typing import TypedDict


class HealthFacility(TypedDict):
	registration_number: str
	facility_name: str
	facility_type: str | None
	owner: str | None
	facility_category: str | None
	license_status: str | None
	is_archived: bool


class HealthFacilityDetail(HealthFacility):
	hie_facility_id: str | None
	facility_code: str | None
	department: str | None
	keph_level: str | None
	registration_fee: str | None
	expiration_date: str | None
	regulatory_body: str | None
	facility_licenses: list[str]
	county: str | None
	sub_county: str | None
	ward: str | None
	constituency: str | None
	telephone_number: str | None
	official_email: str | None
	physical_address: str | None
	open_late_night: bool
	open_whole_day: bool
	open_weekends: bool
	open_public_holiday: bool
	number_of_beds: int | None
	industry: str | None
