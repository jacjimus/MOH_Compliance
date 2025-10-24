import frappe
from compliance_360.utils.common import parse_param
from compliance_360.utils.licenses import get_data_response as get_professional_data
from compliance_360.utils.licenses import get_data_response as get_facility_data
from compliance_360.utils.licenses import get_data
from compliance_360.schemas.format_response import api_response_formatter
from compliance_360.utils.apply_encryption import PIIEncryptionDecryption
from compliance_360.utils.licenses import RecordLicenseType

@frappe.whitelist()
def fetch_metrics(**kwargs):
	payload = frappe._dict(kwargs)

	"""Fetches and returns dashboard data for the Compliance 360 application."""
	agent = frappe.request.headers.get("X-HIE-AGENT")
	debug_mode = parse_param(payload.get("debug_mode"), 0)
	license_type = parse_param(payload.get("license_type"))
	name = parse_param(payload.get("name"), "")
	license_status = parse_param(payload.get("license_status"), "")
	page = parse_param(payload.get("page"), 1)
	page_size = parse_param(payload.get("page_size"), 5)
	start = (page - 1) * page_size
	end = start + page_size


	valid_license_types = [license_type.value for license_type in RecordLicenseType]

	if license_type and license_type not in valid_license_types:
		frappe.local.response["http_status_code"] = 400
		frappe.local.response["error"] = f"license_type should be either '{RecordLicenseType.FACILITY.value}' or '{RecordLicenseType.PROFESSIONAL.value}'."
		return

	if not agent:
		frappe.local.response["http_status_code"] = 401
		frappe.local.response["error"] = "Failed to authorize the request."
		return

	card_metrics = {}
	data_response = {}

	# return license_type, (license_type == RecordLicenseType.PROFESSIONAL.value), RecordLicenseType.PROFESSIONAL.value

	if license_type == RecordLicenseType.PROFESSIONAL.value:

		all_professional_licenses_count = get_professional_data(items=get_data(filters={}, record_type=RecordLicenseType.PROFESSIONAL), record_type=RecordLicenseType.PROFESSIONAL.value)[1]
		expired_professional_licenses_count = get_professional_data(items=get_data(filters=dict(license_status="Expired"), record_type=RecordLicenseType.PROFESSIONAL.value), record_type=RecordLicenseType.PROFESSIONAL.value)[1]
		approved_professional_licenses_count = get_professional_data(items=get_data(filters=dict(license_status="Approved"), record_type=RecordLicenseType.PROFESSIONAL.value), record_type=RecordLicenseType.PROFESSIONAL.value)[1]
		denied_professional_licenses_count = get_professional_data(items=get_data(filters=dict(license_status="Denied"), record_type=RecordLicenseType.PROFESSIONAL.value), record_type=RecordLicenseType.PROFESSIONAL.value)[1]

		card_metrics = dict(
			total_professional_licenses_count=all_professional_licenses_count,
			expired_professional_licenses_count=expired_professional_licenses_count,
			denied_professional_licenses_count=denied_professional_licenses_count,
			approved_professional_licenses_count=approved_professional_licenses_count
		)
		data_response = {
			**card_metrics,
			# "all_professional_licenses": all_professional_licenses,
			# "expired_professional_licenses": expired_professional_licenses,
			# "denied_professional_licenses": denied_professional_licenses,
			# "approved_professional_licenses": approved_professional_licenses
		}
	else:
		all_facility_licenses_count = get_facility_data(items=get_data(filters={}, record_type=RecordLicenseType.FACILITY.value), record_type=RecordLicenseType.FACILITY.value)[1]
		expired_facility_licenses_count = get_facility_data(items=get_data(filters=dict(license_status="Expired"), record_type=RecordLicenseType.FACILITY.value), record_type=RecordLicenseType.FACILITY.value)[1]
		denied_facility_licenses_count = get_facility_data(items=get_data(filters=dict(license_status="Denied"), record_type=RecordLicenseType.FACILITY.value), record_type=RecordLicenseType.FACILITY.value)[1]
		approved_facility_licenses_count = get_facility_data(items=get_data(filters=dict(license_status="Approved"), record_type=RecordLicenseType.FACILITY.value), record_type=RecordLicenseType.FACILITY.value)[1]

		card_metrics = dict(
			total_facility_licenses_count=all_facility_licenses_count,
			expired_facility_licenses_count=expired_facility_licenses_count,
			denied_facility_licenses_count=denied_facility_licenses_count,
			approved_facility_licenses_count=approved_facility_licenses_count
		)

		data_response = {
			**card_metrics,
			# "all_facility_licenses": all_facility_licenses,
		 	# "expired_facility_licenses": expired_facility_licenses,
			# "denied_facility_licenses": denied_facility_licenses,
			# "approved_facility_licenses": approved_facility_licenses,
		}


	if debug_mode:
		return api_response_formatter(
			success=True,
			data=data_response,
			status_code=200,
			pagination=dict(
				current_page=page,
				page_size=page_size,
				start=start,
				#end=min(end, len(professional_licenses)),
				#count=len(professional_licenses),
				),
			)

	response = PIIEncryptionDecryption(payload=data_response, agent=agent).encrypt_payload()
	return api_response_formatter(
		success=True,
		data=response,
		status_code=200,
		pagination=dict(
			current_page=page,
			page_size=page_size,
			start=start,
			#end=min(end, len(professional_licenses)),
			#count=len(professional_licenses),
			),
		)
