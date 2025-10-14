from pydantic import BaseModel
from typing import Optional

class LicenseRecord(BaseModel):
	license_reference: str
	payment_status: str
	license_type: str
	professional_license_status: Optional[str]
	facility_license_status: Optional[str]
