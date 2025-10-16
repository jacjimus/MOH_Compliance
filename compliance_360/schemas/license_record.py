from pydantic import BaseModel, Field
from typing import Optional

class LicenseRecord(BaseModel):
	license_id: str
	license_status: str
	payment_status: Optional[str] = Field(default=None)
	license_type: Optional[str] = Field(default = None)
	category_of_practice: Optional[str] = Field(default=None)
	comment: Optional[str] = Field(default=None)