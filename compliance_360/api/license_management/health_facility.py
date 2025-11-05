
import frappe
from typing import Any, List
from compliance_360.utils.common import parse_param
from compliance_360.schemas.format_response import api_response_formatter

from compliance_360.schemas.facility_license import (
	FacilityLicense,
	FacilityLicenseDetail,
)
from compliance_360.schemas.license_record import LicenseRecord, LicenseActionEnum, LicenseStatusEnum

from compliance_360.utils.apply_encryption import PIIEncryptionDecryption
from compliance_360.utils.common import extract_license_record_fields, get_license_action_dict
from compliance_360.api.settings.config import fetch_facility_license_actions
from compliance_360.utils.licenses import get_data_response, get_data, RecordLicenseType


@frappe.whitelist()
def get_health_facilities(**kwargs):
	"""
	Fetch health facility licenses
	"""
	payload = kwargs

	if isinstance(payload, str):
		payload = frappe.parse_json(payload)

	hie_facility_id = parse_param(payload.get("facility_id"))
	facility_name = parse_param(payload.get("facility_name"))
	license_id = parse_param(payload.get("id"))
	license_status = parse_param(payload.get("status"))
	minimize = parse_param(payload.get("minimize"), False)
	is_archived = parse_param(payload.get("is_archived"), False)


	debug_mode = parse_param(payload.get("debug_mode"), False)
	page = parse_param(payload.get("page"), 1)
	page_size = parse_param(payload.get("page_size"), 5)

	start = (page - 1) * page_size
	end = start + page_size

	agent = frappe.request.headers.get("X-HIE-AGENT")

	if not agent:
		frappe.local.response["http_status_code"] = 401
		frappe.local.response["error"] = "Failed to authorize the request."
		return

	health_facility_filters = {}

	if hie_facility_id:
		health_facility_filters["hie_facility_id"] = hie_facility_id
	if facility_name:
		health_facility_filters["facility_name"] = facility_name
	if license_id:
		health_facility_filters["name"] = license_id
	if license_status:
		health_facility_filters["license_status"] = license_status
	if is_archived:
		health_facility_filters["is_archived"] = is_archived

	response = []

	try:
		facilities = get_data(filters=health_facility_filters, page_size=page_size, start=start, record_type=RecordLicenseType.FACILITY.value)
		response, total_count = get_data_response(items=facilities, record_type=RecordLicenseType.FACILITY.value, minimize=minimize)

		if debug_mode:
			return api_response_formatter(
				success=True,
				data=response,
				status_code=200,
				pagination=dict(
					current_page=page,
					page_size=page_size,
					start=start,
					end=min(end, total_count),
					count=total_count,
				),
			)

		response = PIIEncryptionDecryption(payload=response, agent=agent).encrypt_payload()
		return api_response_formatter(
			success=True,
			data=response,
			status_code=200,
			pagination=dict(
				current_page=page,
				page_size=page_size,
				start=start,
				end=min(end, total_count),
				count=total_count,
			),
		)

	except frappe.ValidationError as ve:
		frappe.log_error("Validation errors", str(ve))
		frappe.local.response["http_status_code"] = 417
		frappe.local.response["error"] = "Failed to Fetch Health Facility License."
		return
	except Exception as e:
		frappe.log_error("Unexpected errors", str(e))
		frappe.local.response["http_status_code"] = 500
		frappe.local.response["error"] = "Unexpected error occurred. Please try again!"
		return


	except frappe.ValidationError as ve:
		frappe.log_error("Validation errors", str(ve))
		frappe.local.response["http_status_code"] = 417
		frappe.local.response["error"] = "Failed to Fetch Health Facility License."
		return
	except Exception as e:
		frappe.log_error("Unexpected errors", str(e))
		frappe.local.response["http_status_code"] = 500
		frappe.local.response["error"] = "Unexpected error occurred. Please try again!"
		return
