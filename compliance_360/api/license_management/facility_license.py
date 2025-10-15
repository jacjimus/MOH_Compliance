import frappe
from compliance_360.utils.common import parse_param
from compliance_360.schemas.format_response import api_response_formatter
from typing import Any, List

from compliance_360.schemas.facility_license import (
	FacilityLicense,
	FacilityLicenseDetail,
)

from compliance_360.utils.apply_encryption import PIIEncryptionDecryption
from compliance_360.utils.common import extract_license_record_fields



@frappe.whitelist()
def fetch_health_facility_license(**kwargs):
	"""
	Fetch health facility licenses
	"""
	payload = kwargs

	if isinstance(payload, str):
		payload = frappe.parse_json(payload)

	hie_facility_id = parse_param(payload.get("facility_id"))
	facility_name = parse_param(payload.get("facility_name"))
	license_id = parse_param(payload.get("id"))

	debug_mode = parse_param(payload.get("debug_mode"), False)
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

	health_facility_filters = {}

	if hie_facility_id:
		health_facility_filters["hie_facility_id"] = hie_facility_id
	if facility_name:
		health_facility_filters["facility_name"] = facility_name
	if license_id:
		health_facility_filters["name"] = license_id

	response = []
	try:
		response, total_count = get_data(filters=health_facility_filters, minimize=minimize, start=start, end=end)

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

def get_data(**kwargs: dict) -> List[Any]:
	# health_facility_filters: dict, minimize: bool, start: int, page_size: int
	filters = kwargs.get("health_facility_filters", {})
	minimize = kwargs.get("minimize", False)
	start = kwargs.get("start", 0)
	page_size = kwargs.get("page_size", 10)

	facility_licenses = frappe.get_list(
			"Facility License",
			fields=["name"],
			filters=filters,
			limit_start=start,
			limit_page_length=page_size,
		)

	total_count = len(facility_licenses)

	# Doing this to fetch the licenses field
	facility_licenses_doc = [
			frappe.get_doc(
				"Facility License",
				facility_license.name,
			)
			for facility_license in facility_licenses
		]


	if minimize:
		response = [
			FacilityLicense(
				id=record.name,
				hie_facility_id=record.hie_facility_id,
				facility_name=record.facility_name,
			).model_dump()
			for record in facility_licenses_doc
		]
	else:
		# res1 = []
		# for record in facility_licenses_doc:
		# 	for field in record.facility_licenses:
		# 		res1.append(field.get('category_of_practice'))
		# frappe.log_error("Res", res1)

		response = [
			FacilityLicenseDetail(
				id=record.name,
				hie_facility_id=record.hie_facility_id,
				facility_name=record.facility_name,
				facility_licenses=extract_license_record_fields(record.facility_licenses),
			).model_dump()
			for record in facility_licenses_doc
		]

	return (response, total_count)
