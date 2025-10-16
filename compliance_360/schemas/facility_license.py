from pydantic import BaseModel
from compliance_360.schemas.license_record import LicenseRecord
from typing import List


class FacilityLicense(BaseModel):
	id: str
	hie_facility_id: str
	facility_name: str

class FacilityLicenseDetail(FacilityLicense):
	facility_licenses: List[LicenseRecord]
