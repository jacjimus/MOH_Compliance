import frappe
from .utils import parse_param

@frappe.whitelist()
def fetch_all(**kwargs):
	payload = frappe._dict(kwargs)

	"""Fetches and returns dashboard data for the Compliance 360 application."""
	agent = frappe.request.headers.get("X-HIE-AGENT")
	debug_mode = parse_param(payload.get("debug_mode", 0))
	type = parse_param(payload.get("type", "professional"))
	name = parse_param(payload.get("name", ""))
	license_status = parse_param(payload.get("license_status", ""))
	page = parse_param(payload.get("page"), 1)
	page_size = parse_param(payload.get("page_size"), 10)
	start = (page - 1) * page_size
	end = start + page_size

	if not agent:
			frappe.local.response["http_status_code"] = 401
			frappe.local.response["error"] = "Failed to authorize the request."
			return

	card_metrics = {
		"total_licenses": frappe.db.count("License Record"),
		"expired_licenses": frappe.db.count("License Record", filters={"license_status": "Expired"}),
		"approved_licenses": frappe.db.count("License Record", filters={"license_status": "Approved"}),
		"denied_licenses": frappe.db.count("License Record", filters={"license_status": "Denied"}),
	}
	_filters = {}
	if name:
		_filters["name"] = name
	if license_status:
		_filters["issue_status"] = license_status

	try:
		# total_count = frappe.db.count("Compliance Issue", filters=compliance_filters)
		# all_issues = frappe.get_all("Compliance Issue", filters=compliance_filters, pluck="name")
		licenses = frappe.get_all(
			"Professional Licenses",
			fields=["*"],
			filters=_filters,
			limit_start=start,
			limit_page_length=page_size,
		)

		total_count = len(licenses)


		response_payload = [
			ProfessionalLicenses(
					id=i.get("name"),
					date=i.get("date"),
					facility_name=i.get("facility_name"),
					issue_description=i.get("issue_description"),
					issue_status=i.get("issue_status"),
					resolution_note=i.get("resolution_note"),
				).model_dump()
				for i in compliance_issues
			]
		if debug_mode:
			return api_response_formatter(
				success=True,
				data=response_payload,
				status_code=200,
				pagination=dict(
					current_page=page,
					page_size=page_size,
					start=start,
					end=min(end, total_count),
					count=total_count,
				),
			)
		encrypted_payload = PIIEncryptionDecryption(payload=response_payload, agent=agent).encrypt_payload()
		return api_response_formatter(
			success=True,
			data=encrypted_payload,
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
		frappe.local.response["error"] = "Failed to load compliance issues."
		return
	except Exception as e:
		frappe.log_error("Unexpected errors", str(e))
		frappe.local.response["http_status_code"] = 500
		frappe.local.response["error"] = "Unexpected error occurred. Please try again!"
		return




	return card_metrics
