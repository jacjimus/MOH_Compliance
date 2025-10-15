import frappe
from compliance_360.utils.common import parse_param
from compliance_360.api.license_management.professional_license import get_data as get_professional_data
from compliance_360.api.license_management.facility_license import get_data as get_facility_data
from compliance_360.schemas.format_response import api_response_formatter
from compliance_360.utils.apply_encryption import PIIEncryptionDecryption

@frappe.whitelist()
def fetch_metrics(**kwargs):
	payload = frappe._dict(kwargs)

	"""Fetches and returns dashboard data for the Compliance 360 application."""
	agent = frappe.request.headers.get("X-HIE-AGENT")
	debug_mode = parse_param(payload.get("debug_mode"), 0)
	type = parse_param(payload.get("license_type"))
	name = parse_param(payload.get("name"), "")
	license_status = parse_param(payload.get("license_status"), "")
	page = parse_param(payload.get("page"), 1)
	page_size = parse_param(payload.get("page_size"), 10)
	start = (page - 1) * page_size
	end = start + page_size

	if(type not in ["professional license", "facility license"]):
		frappe.local.response["http_status_code"] = 400
		frappe.local.response["error"] = "license_type should be either 'Professional License' or 'Facility License'."
		return

	if not agent:
			frappe.local.response["http_status_code"] = 401
			frappe.local.response["error"] = "Failed to authorize the request."
			return
	filter = {"parenttype": type}

	card_metrics = {
		"total_licenses": count_records({}),
		"expired_licenses": count_records({**filter, "license_status": "Expired"}),
		"approved_licenses": count_records({**filter,"license_status": "Approved"}),
		"denied_licenses": count_records({**filter,"license_status": "Denied"}),
	}


	minimize=False
	professional_licenses = get_professional_data(filters={}, minimize=minimize, start=start, end=end)
	facility_licenses = get_facility_data(filters={}, minimize=minimize, start=start, end=end)
	data_response = {**card_metrics, "professional_licenses": professional_licenses, "facility_licenses": facility_licenses}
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


def count_records(filters):
	return len(frappe.get_list(
	"License Record",
	filters=filters,
	fields=["name"],
	limit_page_length=0,
	ignore_permissions=False
	))
