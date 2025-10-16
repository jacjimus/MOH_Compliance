from pydantic import BaseModel, Field
from typing import Optional

class LicenseRecord(BaseModel):
	license_reference: str
	payment_status: Optional[str] = Field(default=None)
	license_type: str
	category_of_practice: Optional[str] = Field(default=None)
	comment: Optional[str] = Field(default=None)
