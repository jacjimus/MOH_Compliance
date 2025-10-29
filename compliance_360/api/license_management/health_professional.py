import frappe
from compliance_360.utils.common import parse_param
from compliance_360.schemas.format_response import api_response_formatter
from typing import Any, List

from compliance_360.schemas.health_professional import (
	HealthProfessional,
	HealthProfessionalDetail,
)
from compliance_360.schemas.license_record import LicenseRecord
from compliance_360.utils.apply_encryption import PIIEncryptionDecryption
from compliance_360.utils.common import extract_license_record_fields
from compliance_360.utils.licenses import get_data_response, get_data
from compliance_360.utils.licenses import RecordLicenseType

@frappe.whitelist()
def get_health_professionals(**kwargs):
	"""
	Fetch health professional licenses
	"""
	payload = kwargs

	if isinstance(payload, str):
		payload = frappe.parse_json(payload)

	license_no = parse_param(payload.get("license_no"))
	identification_no = parse_param(payload.get("identification_no"))
	identification_type = parse_param(payload.get("identification_type"))
	first_name = parse_param(payload.get("first_name"))
	middle_name = parse_param(payload.get("middle_name"))
	last_name = parse_param(payload.get("last_name"))
	debug_mode = parse_param(payload.get("debug_mode"), False)
	license_status = parse_param(payload.get("status"))
	is_archived = parse_param(payload.get("is_archived"), False)
	minimize = parse_param(payload.get("minimize"), False)
	page = parse_param(payload.get("page"), 1)
	page_size = parse_param(payload.get("page_size"), 5)

	start = (page - 1) * page_size
	end = start + page_size

	agent = frappe.request.headers.get("X-HIE-AGENT")

	if not agent:
		frappe.response["http_status_code"] = 400
		frappe.response["error"] = "Missing X-HIE-AGENT header"
		return

	health_professional_filters = {}

	if license_no:
		health_professional_filters["license_reference"] = license_no
	if identification_no:
		health_professional_filters["identification_number"] = identification_no
	if first_name:
		health_professional_filters["first_name"] = first_name
	if middle_name:
		health_professional_filters["middle_name"] = middle_name
	if identification_type:
		health_professional_filters["identification_type"] = identification_type
	if last_name:
		health_professional_filters["last_name"] = last_name
	if license_status:
		health_professional_filters["license_status"] = license_status
	if is_archived:
		health_professional_filters["is_archived"] = is_archived

	response = []
	try:
		professionals = get_data(filters=health_professional_filters, page_size=page_size, start=start, record_type=RecordLicenseType.PROFESSIONAL.value)
		response, total_count = get_data_response(filters=health_professional_filters, items=professionals, record_type=RecordLicenseType.PROFESSIONAL.value, minimize=minimize)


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
		frappe.local.response["error"] = "Failed to Fetch Health Professional License."
		return
	except Exception as e:
		frappe.log_error("Unexpected errors", str(e))
		frappe.local.response["http_status_code"] = 500
		frappe.local.response["error"] = str(e)
		return
