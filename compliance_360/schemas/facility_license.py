# from pydantic import BaseModel
from compliance_360.schemas.license_record import LicenseRecord
from typing import List, TypedDict, Optional


class FacilityLicense(TypedDict):
	facility_name: Optional[str]
	facility_id: Optional[str]
	license_number: Optional[str]
	category: Optional[str]
	owner: Optional[str]
	facility_type: Optional[str]
	payment_status: Optional[str]
	status: Optional[str]
	is_archived: bool

class FacilityLicenseDetail(TypedDict): # Should inherit from FacilityLicense
	facility_id: str
	facility_name: str
	facility_licenses: str
