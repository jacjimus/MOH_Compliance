from typing import List, Optional, TypedDict

class HealthFacility(TypedDict):
   facility_id: str
   facility_name: str
   facility_type: Optional[str]
   owner: Optional[str]
   facility_category: Optional[str]
   license_status: Optional[str]
   payment_status: Optional[str]
   is_archived: bool

class HealthFacilityDetail(HealthFacility):
   department: Optional[str]
   keph_level: Optional[str]
   facility_code: Optional[str]
   registration_fee: Optional[str]
   expiration_date: Optional[str]
   regulatory_body: Optional[str]
   facility_licenses: List[str]
   county: Optional[str]
   sub_county: Optional[str]
   ward: Optional[str]
   constituency: Optional[str]
   telephone_number: Optional[str]
   official_email: Optional[str]
   physical_address: Optional[str]
   open_late_night: bool
   open_whole_day: bool
   open_weekends: bool
   open_public_holiday: bool
   numbers_of_beds: Optional[str]
   industry: Optional[str]
