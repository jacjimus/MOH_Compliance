import frappe
import json
from frappe import _
from compliance_360.schemas.example_schema import api_response, ComplianceIssue
from compliance_360.api.configurations import combine_configurations_status
from compliance_360.utils.apply_encryption import PIIEncryptionDecryption


@frappe.whitelist()
def fetch_issues():
	"""
	Fetch Compliance Issue

	Returns:
	    A list of all Compliance Issues
	"""
	compliance_issues = frappe.get_all(
		"Compliance Issue",
		fields=["date", "facility_name", "issue_status", "issue_description", "resolution_note"],
	)
	return api_response(
		success=True,
		data=compliance_issues,
		status_code=200,
		pagination=dict(current_page=1, per_page=30, total_count=len(compliance_issues)),
	)

@frappe.whitelist()
def create_issue(**kwargs):

	data = kwargs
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

	debug_mode:bool = data.get("debug_mode")

	if not date or not facility_name or not issue_status or not issue_description or not resolution_note:
		frappe.local.response["http_status_code"] = 400
		frappe.local.response["error"] = "Missing required parameters."
		return
	
	response = combine_configurations_status()["compliance_issue_status"]
	if issue_status not in response:
		frappe.local.response["http_status_code"] = 400
		frappe.local.response["error"] = "Invalid compliance issue status."
		return
	facility = frappe.get_all("Health Facility", {"name": facility_name}, pluck = "name")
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
	except Exception as e:
		frappe.log_error(e, "Compliance Issue Creation Error")
		return api_response(data="Error when creating compliance issue", status=500)
	
	created_issue = dict(
		timestamp = compliance_issue.get("creation"),
		issue_id = compliance_issue.get("name"),
		date = compliance_issue.get("date"),
		facility_name = compliance_issue.get("facility_name"),
		issue_status = compliance_issue.get("issue_status"),
		description = compliance_issue.get("issue_description"),
		resolution_note = compliance_issue.get("resolution_note")
		)
	if debug_mode:
		return api_response(success=True, data=created_issue, status_code=200)
	return api_response(success=True, data=PIIEncryptionDecryption(payload=created_issue, agent=agent).encrypt_payload(), status_code=200)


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
		return api_response(data="Date cannot be in the future", status=400)

	try:
		compliance_issue = frappe.get_doc("Compliance Issue", name=compliance_issue_id)
		compliance_issue.issue_status = issue_status
		compliance_issue.issue_description = issue_description
		compliance_issue.resolution_note = resolution_note
		compliance_issue.date = date
		compliance_issue.save()
	except Exception as e:
		frappe.log_error(e, "Compliance Issue Update Error")
		return api_response(data="Error when updating compliance issue", status=500)

	return api_response(success=True, data=compliance_issue, status_code=200)
