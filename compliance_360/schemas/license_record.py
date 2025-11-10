from datetime import date, datetime
from enum import Enum
from typing import TypedDict

from pydantic import BaseModel


class LicenseRecord(TypedDict):
	license_number: str
	license_status: str
	date_of_issuance: str | None
	expiry_date: str | None
	payment_status: str | None
	license_fee_paid: str | None
	license_type: str | None
	category_of_practice: str | None
	professional_record_id: str | None
	facility_record_id: str | None
	is_archived: bool
	is_active: bool
	comments: str | None
	license_actioned: str | None
	reporting_channel: str | None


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
	license_start: str | None
	license_end: str | None
	license_cost: float
	comments: str | None
	category_of_practice: str
	license_type: str
	payment_status: str
	license_status: str
	professional_record_id: str
	license_reference: str


class HealthFacilityRecord(BaseModel):
	license_grouping: LicenseOwner
	licensing_body: str
	license_start: str | None
	license_end: str | None
	license_cost: float
	license_status: str
	payment_status: str
	comments: str | None
	facility_record_id: str
	license_reference: str
