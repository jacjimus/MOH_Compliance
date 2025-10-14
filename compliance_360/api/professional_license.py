import frappe
from compliance_360.utils.common import parse_param
from compliance_360.schemas.format_response import api_response_formatter
from typing import Any, List

from compliance_360.schemas.professional_license import (
	ProfessionalLicense,
	ProfessionalLicenseDetail,
)
from compliance_360.schemas.license_record import LicenseRecord
from compliance_360.utils.apply_encryption import PIIEncryptionDecryption


def extract_license_fields(licenses: List[Any]) -> List[LicenseRecord]:
	"""
	Extract license fields from a given license doctype.
	"""
	return [
		LicenseRecord(
			license_reference=field.license_reference if field.license_reference else None,
			license_type=field.license_type if field.license_type else "",
			payment_status=field.payment_status if field.payment_status else None,
			professional_license_status=field.professional_license_status if field.professional_license_status else None,
			facility_license_status=field.facility_license_status if field.facility_license_status else None,
		).model_dump()
		for field in licenses
	]


@frappe.whitelist()
def fetch_health_professional_license(**kwargs):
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
		health_professional_filters["license_number"] = license_no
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

	response = []
	try:
		# all_licenses = frappe.get_list("Professional License", filters=health_professional_filters)
		response,total_count = get_data(health_professional_filters, minimize, start, end)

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

def get_data(health_professional_filters, minimize, start, page_size):
	professional_licenses = frappe.get_list(
			"Professional License",
			fields=["*"],
			filters=health_professional_filters,
			limit_start=start,
			limit_page_length=page_size,
		)

	total_count = len(professional_licenses)

		# Doing this to fetch the licenses field
	professional_license_docs = [
			frappe.get_doc(
				"Professional License",
				pro_license.name,
			)
			for pro_license in professional_licenses
		]

	if minimize:
			response = [
				ProfessionalLicense(
					license_number=record.license_number,
					identification_type=record.identification_type,
					identification_number=record.identification_number,
				).model_dump()
				for record in professional_license_docs
			]
	else:
		response = [
			ProfessionalLicenseDetail(
				license_number=record.license_number,
				identification_type=record.identification_type,
				identification_number=record.identification_number,
				first_name=record.first_name,
				middle_name=record.middle_name,
				last_name=record.last_name,
				date_of_birth=record.date_of_birth,
				gender=record.gender,
				licenses=extract_license_fields(record.licenses),
			).model_dump()
			for record in professional_license_docs
		]
	return response, total_count
