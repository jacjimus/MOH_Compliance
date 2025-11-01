from pydantic import BaseModel
from typing import Optional, Dict, Any, List, TypedDict
from enum import Enum
from datetime import datetime, date

class LicenseRecord(TypedDict):
	license_number: str
	license_status: str
	date_of_issuance: Optional[date]
	expiry_date: Optional[date]
	payment_status: Optional[str]
	license_fee_paid: Optional[str]
	license_type: Optional[str]
	category_of_practice: Optional[str]
	professional_record_id: Optional[str]
	facility_record_id: Optional[str]
	is_archived: bool
	comments: Optional[str]
	license_actioned: Optional[str]

class LicenseOwner(str, Enum):
	FACILITY = "Health Facility"
	PROFESSIONAL = "Health Professional"

class LicenseActionEnum(Enum):
	IN_REVIEW = "In Review"
	APPROVE = "Approve"
	DENIED = "Denied"
	RENEWAL_REVIEW = "Renewal Review"
	EXPIRED = "Expired"
	SUSPENDED = "Suspended"
	REQUEST_INFO = "Request Info"

class LicenseStatusEnum(Enum):
	PENDING_REVIEW = "Pending Review"
	EXPIRED = "Expired"
	SUSPENDED = "Suspended"
	REVOKED = "Revoked"
	VALID = "Valid"

class ProfessionalRecord(BaseModel):
	license_grouping: LicenseOwner
	licensing_body: str
	license_start: date
	license_end: date
	license_cost: float
	comments: Optional[str]
	category_of_practice: str
	license_type: str
	payment_status: str
	license_status: str
	professional_record_id: str
	license_reference:str

class HealthFacilityRecord(BaseModel):
	license_grouping: LicenseOwner
	licensing_body: str
	license_start: date
	license_end: date
	license_cost: float
	license_status: str
	payment_status: str
	comments: Optional[str]
	facility_record_id:str
	license_reference:str
