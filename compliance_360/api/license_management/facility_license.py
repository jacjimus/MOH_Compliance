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

	response = []
	try:
		response, total_count = get_data(filters = health_facility_filters, start = start, end = end)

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

# def get_data(**kwargs: dict) -> List[Any]:
# 	# health_facility_filters: dict, minimize: bool, start: int, page_size: int
# 	filters = kwargs.get("health_facility_filters", {})
# 	minimize = kwargs.get("minimize", False)
# 	start = kwargs.get("start", 0)
# 	page_size = kwargs.get("page_size", 10)
	
# 	facility_licenses = frappe.get_list(
# 			"Facility License",
# 			fields=["name"],
# 			filters=filters,
# 			limit_start=start,
# 			limit_page_length=page_size,
# 		)

# 	total_count = len(facility_licenses)

# 	# Doing this to fetch the licenses field
# 	facility_licenses_doc = [
# 			frappe.get_doc(
# 				"Facility License",
# 				facility_license.name,
# 			)
# 			for facility_license in facility_licenses
# 		]


# 	if minimize:
# 		response = [
# 			FacilityLicense(
# 				id=record.name,
# 				hie_facility_id=record.hie_facility_id,
# 				facility_name=record.facility_name,
# 			).model_dump()
# 			for record in facility_licenses_doc
# 		]
# 	else:
# 		# res1 = []
# 		# for record in facility_licenses_doc:
# 		# 	for field in record.facility_licenses:
# 		# 		res1.append(field.get('category_of_practice'))
# 		# frappe.log_error("Res", res1)

# 		response = [
# 			FacilityLicenseDetail(
# 				id=record.name,
# 				hie_facility_id=record.hie_facility_id,
# 				facility_name=record.facility_name,
# 				facility_licenses=extract_license_record_fields(record.facility_licenses),
# 			).model_dump()
# 			for record in facility_licenses_doc
# 		]

# 	return (response, total_count)

def get_data(**kwargs: dict) -> List[Any]:
	filters = kwargs.get("health_facility_filters", {})
	start = kwargs.get("start", 0)
	page_size = kwargs.get("page_size", 10)
	
	facilities = frappe.get_list(
			"Facility License",
			fields=["name"],
			filters=filters,
			limit_start=start,
			limit_page_length=page_size,
		)
	total_count = len(facilities)

	facility_records = []

	for fac in facilities:
		licenses = []
		facility_license_details = {}
		fac_record = frappe.get_doc("Facility License", fac)

		facility_license_details["name"] = fac_record.get("facility_name")
		facility_license_details["facility_id"] = fac_record.get("hie_facility_id")

		fac_licenses = fac_record.get("facility_licenses", [])
		if fac_licenses:
			for lic in fac_licenses:
				# Extract from License Records
				lic_ref = lic.get("license_reference")
				lic_doc = frappe.get_doc("License Records", lic_ref)

				comments = lic_doc.get("comments", "")
				lic_status = lic_doc.get("license_status", "")
				category = lic_doc.get("category_of_practice", "")
				lic_type = lic_doc.get("license_type", "")
				pay_status = lic_doc.get("payment_status", "")
				# created = lic_doc.get("creation")
				# modified = lic_doc.get("modified")

				licenses.append(
					LicenseRecord(
						license_id = lic_ref,
						license_status = lic_status,
						payment_status = pay_status,
						license_type = lic_type,
						category_of_practice = category,
						comment = comments
					).model_dump()
				)
		
		facility_license_details["facility_licenses"] = licenses
		facility_records.append(facility_license_details)
	return facility_records, total_count
