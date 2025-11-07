from pydantic import BaseModel
from typing import Optional, Dict, Any, List, TypedDict
from enum import Enum
from datetime import datetime, date

class LicenseRecord(TypedDict):
	license_number: str
	license_status: str
	date_of_issuance: Optional[str]
	expiry_date: Optional[str]
	payment_status: Optional[str]
	license_fee_paid: Optional[str]
	license_type: Optional[str]
	category_of_practice: Optional[str]
	professional_record_id: Optional[str]
	facility_record_id: Optional[str]
	is_archived: bool
	comments: Optional[str]
	license_actioned: Optional[str]
	reporting_channel: Optional[str]

class LicenseOwner(str, Enum):
	FACILITY = "Health Facility"
	PROFESSIONAL = "Health Professional"

class LicenseActionEnum(Enum):
	REVIEW = "Review"
	APPROVE = "Approve"
	DENY = "Deny"
	RENEWAL_REVIEW = "Renewal Review"
	REQUEST_INFO = "Request Info"
	SET_EXPIRED = "Set Expired"
	SUSPEND = "Suspend"

class LicenseStatusEnum(Enum):
	IN_REVIEW = "In Review"
	APPROVED = "Approved"
	DENIED = "Denied"
	RENEWAL_REVIEWED = "Renewal Reviewed"
	INFO_REQUESTED = "Info Requested"
	EXPIRED = "Expired"
	SUSPENDED = "Suspended"

class ProfessionalRecord(BaseModel):
	license_grouping: LicenseOwner
	licensing_body: str
	license_start: Optional[str]
	license_end: Optional[str]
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
	license_start: Optional[str]
	license_end: Optional[str]
	license_cost: float
	license_status: str
	payment_status: str
	comments: Optional[str]
	facility_record_id:str
	license_reference:str
