from datetime import datetime

import frappe
from consent_management.consent_management.api.auth import auth_required
from frappe import _

from compliance_360.api.configurations import combine_configurations_status
from compliance_360.api.helpers import ComplianceIssuesHelper, generate_issue_hash
from compliance_360.schemas.compliance_issue import ComplianceIssueSort, SortingIssuesCriteria
from compliance_360.schemas.format_response import api_response_formatter
from compliance_360.utils.apply_encryption import PIIEncryptionDecryption
from compliance_360.utils.common import parse_param

# @frappe.whitelist()
# @auth_required()
# def fetch_facilities():
# 	return frappe.get_list("Facility Record", fields=["name"])


@frappe.whitelist()
@auth_required()
def fetch_issues(**kwargs):
	payload = kwargs
	payload.pop("cmd", None)
	if isinstance(payload, str):
		payload = frappe.parse_json(payload)

	minimize = int(payload.get("minimize", 0))
	debug_mode = int(payload.get("debug_mode", 0))
	recent_limit = int(payload.get("limit", 100))
	sort_criteria = payload.get("sort_criteria", "desc").lower()  # asc, desc, recent

	if sort_criteria and sort_criteria not in SortingIssuesCriteria.__members__:
		frappe.local.response["http_status_code"] = 400
		frappe.local.response["error"] = "Invalid request."
		return

	criteria = ComplianceIssueSort(sort_criteria=sort_criteria)._to_dict()

	issue_status = (payload.get("status", "")).title()
	issue_id = payload.get("id")
	page = int(payload.get("page", 1))
	page_size = int(payload.get("page_size", 5))
	facility_record_id = (payload.get("facility_id") or "").upper()

	start = (page - 1) * page_size
	end = start + page_size

	issue_statuses = combine_configurations_status().get("compliance_issue_status", [])

	agent = frappe.request.headers.get("X-HIE-AGENT")
	if not agent:
		frappe.local.response["http_status_code"] = 401
		frappe.local.response["error"] = "Failed to authorize the request."
		return

	if issue_status and issue_status not in [status.title() for status in issue_statuses]:
		frappe.local.response["http_status_code"] = 400
		frappe.local.response["error"] = "Invalid compliance issue status."
		return

	sort_filters = {}
	compliance_filters = {}
	if issue_id:
		compliance_filters["name"] = issue_id
	if issue_status:
		compliance_filters["issue_status"] = issue_status
	if facility_record_id:
		compliance_filters["facility_record_id"] = facility_record_id

	try:
		total_records = frappe.get_list(
			"Compliance Issue",
			filters=compliance_filters,
			fields=["name"],
			order_by="creation desc"
			if sort_criteria == "recent"
			else f"creation {criteria.get('sort_criteria').value}",
		)
		total_count = len(total_records)

		if sort_criteria == "recent":
			sort_filters["order_by"] = "creation desc"
			recent_issue_names = [r["name"] for r in total_records[:recent_limit]]
			paginated_issue_names = recent_issue_names[start:end]

			compliance_issues = []
			if paginated_issue_names:
				compliance_issues = frappe.get_list(
					"Compliance Issue",
					fields=["*"],
					filters={"name": ["in", paginated_issue_names]},
					order_by="creation desc",
				)
		else:
			sort_direction = criteria.get("sort_criteria").value
			sort_filters["order_by"] = f"creation {sort_direction}"
			compliance_issues = frappe.get_list(
				"Compliance Issue",
				fields=["*"],
				filters=compliance_filters,
				**sort_filters,
				limit_start=start,
				limit_page_length=page_size,
			)
		# return compliance_issues
		if minimize:
			response_payload = ComplianceIssuesHelper(issues=compliance_issues).extract_compliance_details()
		else:
			response_payload = ComplianceIssuesHelper(issues=compliance_issues).extract_compliance_details(
				all=True
			)

		pagination_data = dict(
			current_page=page,
			page_size=page_size,
			start=start,
			end=min(end, total_count),
			count=total_count,
		)

		if debug_mode:
			return api_response_formatter(
				success=True,
				data=response_payload,
				status_code=200,
				pagination=pagination_data,
			)
		# return response_payload
		encrypted_payload = PIIEncryptionDecryption(payload=response_payload, agent=agent).encrypt_payload()
		return api_response_formatter(
			success=True,
			data=encrypted_payload,
			status_code=200,
			pagination=pagination_data,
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
@auth_required()
def create_issue(**kwargs):
	data = kwargs
	data.pop("cmd", None)
	if isinstance(data, str):
		data = frappe.parse_json(data)

	agent = frappe.request.headers.get("X-HIE-AGENT")

	date = parse_param(data.get("date")) or str(datetime.today().date())
	facility_id = (parse_param(data.get("facility_id")) or "").upper()
	issue_status = (parse_param(data.get("issue_status")) or "").title()
	issue_description = (parse_param(data.get("issue_description"))).capitalize()
	resolution_note = (parse_param(data.get("resolution_note")) or "").capitalize()
	non_compliance_type = (parse_param(data.get("non_compliance_type")) or "").title()
	issue_type = data.get("issue_type", "Non Compliance")
	# debug_mode = int(data.get("debug_mode")) or 0
	debug_mode = int(data.get("debug_mode", 0))

	# Validate required fields
	required_fields = ["facility_id", "issue_description"]
	missing_fields = [f for f in required_fields if not data.get(f)]

	if missing_fields:
		frappe.local.response["http_status_code"] = 400
		frappe.local.response["error"] = "Missing required fields."
		return

	if not agent:
		frappe.local.response["http_status_code"] = 401
		frappe.local.response["error"] = "Failed to authorize the request."
		return

	facility_name = ComplianceIssuesHelper(facility_id=facility_id).extract_facility_name()

	# Check if issue status is valid
	issue_statuses = combine_configurations_status()["compliance_issue_status"]
	if issue_status and issue_status not in [status.title() for status in issue_statuses]:
		frappe.local.response["http_status_code"] = 400
		frappe.local.response["error"] = "Invalid compliance issue status."
		return

	# Check for duplicate issue
	issue_hash = generate_issue_hash(
		facility_record_id=facility_id,
		reported_date=date,
		issue_description=issue_description,
		issue_status=issue_status,
	)
	exists = frappe.db.exists("Compliance Issue", {"compliance_issue_hash": issue_hash})

	if exists:
		frappe.local.response["http_status_code"] = 400
		frappe.local.response["error"] = "A similar compliance issue already exists."
		return

	try:
		# Create a new compliance issue
		if not issue_status:
			issue_status = "Pending Review"

		compliance_issue = frappe.get_doc(
			{
				"doctype": "Compliance Issue",
				"reported_date": date,
				"facility_record_id": facility_id,
				"issue_status": issue_status,
				"issue_description": issue_description,
				"resolution_note": resolution_note,
				"compliance_issue_hash": issue_hash,
				"issue_type": issue_type,
				"non_compliance_type": non_compliance_type,
			}
		)
		compliance_issue.save()
		frappe.db.commit()

		created_issue = dict(
			timestamp=compliance_issue.get("creation"),
			issue_id=compliance_issue.get("name"),
			date=compliance_issue.get("reported_date"),
			facility_id=compliance_issue.get("facility_record_id"),
			facility_name=facility_name,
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
@auth_required()
def update_issue(**kwargs):
	payload = kwargs
	payload.pop("cmd", None)

	if isinstance(payload, str):
		payload = frappe.parse_json(payload)

	compliance_issue_id = (parse_param(payload.get("id")) or "").upper()
	issue_status = (parse_param(payload.get("issue_status")) or "").title()
	issue_description = parse_param(payload.get("issue_description"))
	resolution_note = parse_param(payload.get("resolution_note")) or ""
	non_compliance_type = (parse_param(payload.get("non_compliance_type")) or "").title()
	issue_action = (parse_param(payload.get("action")) or "").title()
	channel = parse_param(payload.get("notification_channel")) or ""
	channel = channel.upper() if channel.lower() == "sms" else channel.title()

	agent = frappe.request.headers.get("X-HIE-AGENT")
	debug_mode = int(payload.get("debug_mode", 0))

	if not compliance_issue_id:
		frappe.local.response["http_status_code"] = 400
		frappe.local.response["error"] = "Compliance Issue ID is required"
		return

	if not issue_action or not issue_description:
		frappe.local.response["http_status_code"] = 400
		frappe.local.response["error"] = "Missing required fields."
		return

	penalty_fee = 0.0
	if issue_action.title() == "Issue Penalty":
		if not non_compliance_type:
			frappe.local.response["http_status_code"] = 400
			frappe.local.response["error"] = "Missing required fields."
			return
		# validate non compliance types and penalties/fines
		config = frappe.get_doc("Regulator Configuration Settings")
		issue_types = config.non_compliance_issue_types
		nct, fee = get_non_compliance_fines(non_compliance_type, issue_types)

		non_compliance_type = nct
		penalty_fee = float(fee)

	issue_statuses = combine_configurations_status().get("compliance_issue_status", [])

	if issue_status and issue_status not in [status.title() for status in issue_statuses]:
		frappe.local.response["http_status_code"] = 400
		frappe.local.response["error"] = "Invalid compliance issue status."
		return

	if not agent:
		frappe.local.response["http_status_code"] = 401
		frappe.local.response["error"] = "Failed to authorize the request."
		return

	try:
		if not frappe.db.exists("Compliance Issue", compliance_issue_id):
			frappe.local.response["error"] = "Compliance Issue does not exist."
			frappe.local.response["http_status_code"] = 400
			return

		compliance_issue = frappe.get_doc("Compliance Issue", compliance_issue_id)
		current_issue_status = compliance_issue.get("issue_status", "")
		current_non_compliance_type = compliance_issue.get("non_compliance_type")
		current_channel = compliance_issue.get("reporting_channel")
		current_penalty_fee = compliance_issue.get("penalty_fee")

		if current_issue_status == "Resolved":
			frappe.local.response["http_status_code"] = 403
			frappe.local.response["error"] = (
				"This compliance issue has already been resolved and cannot be updated."
			)
			return

		if not channel:
			channel = current_channel

		if not penalty_fee:
			penalty_fee = current_penalty_fee

		if not non_compliance_type and current_non_compliance_type:
			non_compliance_type = current_non_compliance_type

		final_actions = ["Issue Warning", "Issue Penalty", "Resolve", "Suspend License"]
		# if current_issue_status == "Pending Review" and issue_action.title() in final_actions:
		# 	issue_status = "Resolved" or current_issue_status

		if current_issue_status == "Pending Review" and issue_action.title() in final_actions:
			issue_status = "Resolved"
		elif not issue_status:
			issue_status = current_issue_status

		compliance_issue.issue_status = issue_status
		compliance_issue.issue_description = issue_description
		compliance_issue.resolution_note = resolution_note
		compliance_issue.non_compliance_type = non_compliance_type
		compliance_issue.penalty_fee = penalty_fee
		compliance_issue.issue_action = issue_action.title()
		compliance_issue.reporting_channel = channel
		compliance_issue.save()

		response = dict(
			id=compliance_issue_id,
			issue_status=issue_status,
			issue_description=issue_description,
			resolution_note=resolution_note,
		)

		if debug_mode:
			return api_response_formatter(success=True, data=response, status_code=200)

		response = PIIEncryptionDecryption(payload=response, agent=agent).encrypt_payload()
		return api_response_formatter(success=True, data=response, status_code=200)

	except Exception as e:
		frappe.log_error("Failed to update issue", str(e))
		frappe.local.response["http_status_code"] = 500
		frappe.local.response["error"] = "Unexpected error occurred. Please try again."
		return


def get_non_compliance_fines(nct, issue_types):
	for issue in issue_types:
		non_compliance_type = issue.get("non_compliance_type", "").mc()
		associated_fee = issue.get("associated_fee", 0)

		if nct == non_compliance_type:
			return non_compliance_type, associated_fee

	return None, None
