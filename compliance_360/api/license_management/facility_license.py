import frappe
from typing import Any, List
from compliance_360.utils.common import parse_param
from compliance_360.schemas.format_response import api_response_formatter

from compliance_360.schemas.facility_license import (
	FacilityLicense,
	FacilityLicenseDetail,
)
from compliance_360.schemas.license_record import LicenseRecord

from compliance_360.utils.apply_encryption import PIIEncryptionDecryption
from compliance_360.utils.common import extract_license_record_fields
from compliance_360.utils.licenses import get_data_response, get_data
from compliance_360.utils.licenses import RecordLicenseType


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



@frappe.whitelist()
def get_health_facility_licenses(**kwargs):

	if isinstance(kwargs, str):
		kwargs = frappe.parse_json(kwargs)

	page = parse_param(kwargs.get("page"), 1)
	page_size = parse_param(kwargs.get("page_size"), 5)
	license_number = parse_param(kwargs.get("license_number"))
	hie_facility_id = parse_param(kwargs.get("facility_id"))
	license_status = parse_param(kwargs.get("license_status"), preserve_case=False)
	is_archived = parse_param(kwargs.get("is_archived"), False)
	payment_status = parse_param(kwargs.get("payment_status"), False)
	facility_code = parse_param(kwargs.get("facility_code"))
	minimize = 0
	start = (page - 1) * page_size
	end = start + page_size
	filters = {}

	if license_number:
		filters["license_number"] = license_number
	if hie_facility_id:
		filters["hie_facility_id"] = hie_facility_id
	if facility_code:
		filters["facility_code"] = facility_code
	if payment_status:
		filters["payment_status"] = payment_status
	if license_status:
		filters["license_status"] = license_status
	if is_archived:
		filters["is_archived"] = is_archived

	items = get_data(filters=filters, page_size=page_size, start=start, record_type=RecordLicenseType.FACILITY.value)
	facilities, total_count = get_data_response(items=items, record_type=RecordLicenseType.FACILITY.value, minimize=minimize)
	response = []

	for facility in facilities:
		licenses = facility.get("facility_licenses", [])
		if licenses and isinstance(licenses, List) and len(licenses) > 0:
			for license in licenses:
				response.append(FacilityLicense(
					facility_name=facility.get("facility_name", None),
					facility_id=facility.get("facility_id", None),
					license_number=license.get("license_number", None),
					category=facility.get("facility_category", None),
					owner=facility.get("owner", None),
					facility_type=facility.get("facility_type", None),
					payment_status=license.get("payment_status", None),
					license_status=license.get("license_status", None),
					is_archived=bool(license.get("is_archived", False))
				))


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
