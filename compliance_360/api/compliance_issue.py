import frappe
from frappe import _
from compliance_360.schemas.example_schema import api_response_v2, ComplianceIssue


@frappe.whitelist()
def fetch():
	"""
	Fetch Compliance Issue

	Returns:
	    A list of all Compliance Issues
	"""
	compliance_issues = frappe.get_all(
		"Compliance Issue",
		fields=["date", "facility_name", "issue_status", "issue_description", "resolution_note"],
	)
	return api_response_v2(
		success=True,
		data=compliance_issues,
		status_code=200,
		pagination=dict(current_page=1, per_page=30, total_count=len(compliance_issues)),
	)


@frappe.whitelist()
def create():
	"""
	Create Compliance Issue

	Request Body:
	    :param date (date): Date when issue was created
	    :param facility_name (str): Facility name associated with the issue
	    :param issue_status (str): Status of the issue
	    :param issue_description (str): Description of the issue
	    :param resolution_note (str): Note on resolution of the issue

	Returns:
	    Compliance Issue
	"""
	compliance_issue = None
	facility = None
	data = frappe.parse_json(frappe.form_dict)

	date = data.get("date")
	facility_name = data.get("facility_name")
	issue_status = data.get("issue_status")
	issue_description = data.get("issue_description")
	resolution_note = data.get("resolution_note")

	# Input validation
	if [value for value in data.values()].count(None) == 5:
		error_message = f"At least one field in {[key for key in data.keys()]} is required"
		return api_response_v2(success=False, data=error_message, message=error_message, status_code=400)

	try:
		# Get facility
		facility = frappe.get_doc("Health Facility", name=facility_name)

	except frappe.DoesNotExistError as e:
		frappe.log_error(e, "Facility Not Found")
		return api_response_v2(success=False, data="Facility not found", status=404)

	try:
		# Create a new compliance issue
		compliance_issue = frappe.get_doc(
			{
				"doctype": "Compliance Issue",
				"date": date,
				"facility_name": facility.name,
				"issue_status": issue_status,
				"issue_description": issue_description,
				"resolution_note": resolution_note,
			}
		).insert()
	except Exception as e:
		frappe.log_error(e, "Compliance Issue Creation Error")
		return api_response_v2(data="Error when creating compliance issue", status=500)

	return api_response_v2(success=True, data=compliance_issue, status_code=201)


@frappe.whitelist()
def update():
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
		return api_response_v2(data="Date cannot be in the future", status=400)

	try:
		compliance_issue = frappe.get_doc("Compliance Issue", name=compliance_issue_id)
		compliance_issue.issue_status = issue_status
		compliance_issue.issue_description = issue_description
		compliance_issue.resolution_note = resolution_note
		compliance_issue.date = date
		compliance_issue.save()
	except Exception as e:
		frappe.log_error(e, "Compliance Issue Update Error")
		return api_response_v2(data="Error when updating compliance issue", status=500)

	return api_response_v2(success=True, data=compliance_issue, status_code=200)
