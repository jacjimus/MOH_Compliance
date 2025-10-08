import frappe
import json
from frappe import _
from compliance_360.schemas.format_response import api_response_formatter
from compliance_360.api.configurations import combine_configurations_status
from compliance_360.utils.apply_encryption import PIIEncryptionDecryption
from compliance_360.schemas.compliance_issue import ComplianceIssue, ComplianceIssues
# from .utils import encrypt_data_using_client_keys



@frappe.whitelist()
def fetch_issues(**kwargs):
	payload = kwargs
	payload.pop("cmd", None)
	if isinstance(payload, str):
		payload = json.loads(payload)
	minimize = int(payload.get("minimize", 0))
	debug_mode = int(payload.get("debug_mode", 0))

	# filters
	issue_status = (
		frappe.request.args.get("status").replace("+", " ").replace("%20", " ").lower()
		if frappe.request.args.get("status")
		else None
	)
	issue_id = frappe.request.args.get("id")
	page = int(frappe.request.args.get("page", 1))
	page_size = int(frappe.request.args.get("page_size", 5))
	facility_name = (
		frappe.request.args.get("facility_name").replace("+", " ").replace("%20", " ").lower()
		if frappe.request.args.get("facility_name")
		else None
	)

	start = (page - 1) * page_size
	end = start + page_size

	compl_status_response = combine_configurations_status().get("compliance_issue_status", [])

	agent = frappe.request.headers.get("X-HIE-AGENT")
	if not agent:
		frappe.local.response["http_status_code"] = 401
		frappe.local.response["error"] = "Failed to authorize the request."
		return

	if issue_status and issue_status not in [status.lower() for status in compl_status_response]:
		frappe.local.response["http_status_code"] = 400
		frappe.local.response["error"] = "Invalid compliance issue status."
		return

	compliance_filters = {}
	if issue_id:
		compliance_filters["name"] = issue_id
	if issue_status:
		compliance_filters["issue_status"] = issue_status
	if facility_name:
		compliance_filters["facility_name"] = facility_name

	try:
		# total_count = frappe.db.count("Compliance Issue", filters=compliance_filters)
		all_issues = frappe.get_all("Compliance Issue", filters=compliance_filters, pluck="name")
		total_count = len(all_issues)
		compliance_issues = frappe.get_all(
			"Compliance Issue",
			fields=["*"],
			filters=compliance_filters,
			limit_start=start,
			limit_page_length=page_size,
		)
		if minimize:
			response_payload = [
				ComplianceIssue(
					id=i.get("name"), date=i.get("date"), facility_name=i.get("facility_name")
				).model_dump()
				for i in compliance_issues
			]
		else:
			response_payload = [
				ComplianceIssues(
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
<<<<<<< HEAD

=======
>>>>>>> 425787e (bug_fix: Added url decoding for issue status url param and changed the access method for url params to frappe.request.args.get)
		encrypted_payload = PIIEncryptionDecryption(payload=response_payload, agent=agent).encrypt_payload()
		# encrypted_payload = encrypt_data_using_client_keys(data=response_payload, agent=agent)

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


@frappe.whitelist()
def create_issue(**kwargs):
	data = kwargs
	data.pop("cmd", None)
	if isinstance(data, str):
		data = json.loads(data)

	compliance_issue = None
	facility = None

	agent = frappe.request.headers.get("X-HIE-AGENT")
	date = data.get("date")
	facility_name = data.get("facility_name")
	issue_status = data.get("issue_status")
	issue_description = data.get("issue_description")
	resolution_note = data.get("resolution_note")

	debug_mode = int(data.get("debug_mode", 0))

	if not agent:
		frappe.local.response["http_status_code"] = 401
		frappe.local.response["error"] = "Failed to authorize the request."
		return

	if not date or not facility_name or not issue_status or not issue_description or not resolution_note:
		frappe.local.response["http_status_code"] = 400
		frappe.local.response["error"] = "Missing required parameters."
		return

	response = combine_configurations_status()["compliance_issue_status"]
	if issue_status not in response:
		frappe.local.response["http_status_code"] = 400
		frappe.local.response["error"] = "Invalid compliance issue status."
		return
	facility = frappe.get_all("Health Facility", {"name": facility_name}, pluck="name")
	if not facility:
		frappe.local.response["http_status_code"] = 400
		frappe.local.response["error"] = "Provided Facility does not exist. Please try again!"
		return
	facility_name = facility[0]

	try:
		compliance_issue = frappe.get_doc(
			{
				"doctype": "Compliance Issue",
				"date": date,
				"facility_name": facility_name,
				"issue_status": issue_status,
				"issue_description": issue_description,
				"resolution_note": resolution_note,
			}
		)
		compliance_issue.save()
		frappe.db.commit()

		created_issue = dict(
			timestamp=compliance_issue.get("creation"),
			issue_id=compliance_issue.get("name"),
			date=compliance_issue.get("date"),
			facility_name=compliance_issue.get("facility_name"),
			issue_status=compliance_issue.get("issue_status"),
			description=compliance_issue.get("issue_description"),
			resolution_note=compliance_issue.get("resolution_note"),
		)
		if debug_mode:
			return api_response_formatter(success=True, data=created_issue, status_code=200)
		return api_response_formatter(
			success=True,
			data=PIIEncryptionDecryption(payload=created_issue, agent=agent).encrypt_payload(),
			status_code=200,
		)
	except Exception as e:
		frappe.log_error("Compliance Issue Creation Error", str(e))
		frappe.local.response["http_status_code"] = 500
		frappe.local.response["error"] = "Unexpected error occurred. Please try again!"
		return


@frappe.whitelist()
def update_issue():
	"""
	Update a compliance issue

		:param compliance_issue_id (str): ID of the compliance issue to update
		:param date (date): Date of the compliance issue update
		:param issue_status (str): New status of the issue
		:param issue_description (str): New description of the issue
		:param resolution_note (str): New resolution note for the issue

		Returns:
			APIResponse: API response with success status and updated compliance issue data
	"""

	request = frappe.parse_json(frappe.form_dict)
	compliance_issue_id = frappe.request.path.split("/")[-2 if frappe.request.path[-1] == "/" else -1]
	date = request.get("date")
	issue_status = request.get("issue_status")
	issue_description = request.get("issue_description")
	resolution_note = request.get("resolution_note")

	# Validate date is in the future
	if date > frappe.utils.nowdate():
		return api_response_formatter(data="Date cannot be in the future", status=400)

	try:
		compliance_issue = frappe.get_doc("Compliance Issue", name=compliance_issue_id)
		compliance_issue.issue_status = issue_status
		compliance_issue.issue_description = issue_description
		compliance_issue.resolution_note = resolution_note
		compliance_issue.date = date
		compliance_issue.save()
	except Exception as e:
		frappe.log_error(e, "Compliance Issue Update Error")
		return api_response_formatter(data="Error when updating compliance issue", status=500)

	return api_response_formatter(success=True, data=compliance_issue, status_code=200)
