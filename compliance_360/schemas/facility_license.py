# from pydantic import BaseModel
from compliance_360.schemas.license_record import LicenseRecord
from typing import List, TypedDict, Optional, Any, Union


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
	facility_licenses: Union[List[Any], str]
