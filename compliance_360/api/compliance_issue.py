import frappe
from frappe import _
from compliance_360.schemas.format_response import api_response_formatter
from compliance_360.api.configurations import combine_configurations_status
from compliance_360.utils.apply_encryption import PIIEncryptionDecryption
from compliance_360.schemas.compliance_issue import ComplianceIssue, ComplianceIssues, SortingIssuesCriteria, ComplianceIssueSort
from compliance_360.utils.common import parse_param

@frappe.whitelist()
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

    issue_status = parse_param(payload.get("status", "")).title()
    issue_id = parse_param(payload.get("id", ""))
    page = parse_param(payload.get("page"), 1)
    page_size = parse_param(payload.get("page_size"), 5)
    facility_name = parse_param(payload.get("facility_name", ""))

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
        frappe.local.response["error"] = f"Invalid compliance issue status. Valid Issue Statuses: {issue_statuses}"
        return

    sort_filters = {}
    compliance_filters = {}
    if issue_id:
        compliance_filters["name"] = issue_id
    if issue_status:
        compliance_filters["issue_status"] = issue_status
    if facility_name:
        compliance_filters["facility_name"] = facility_name

    try:
        total_records = frappe.get_list(
            "Compliance Issue",
            filters=compliance_filters,
            fields = ["name"],
            order_by="creation desc" if sort_criteria == "recent" else f"creation {criteria.get('sort_criteria').value}",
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

        if minimize:
            response_payload = [
                ComplianceIssue(
                    id=i.get("name"),
                    date=i.get("date"),
                    facility_name=i.get("facility_name"),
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
def create_issue(**kwargs):
	data = kwargs
	data.pop("cmd", None)
	if isinstance(data, str):
		data = frappe.parse_json(data)

	compliance_issue = None
	facility = None

	agent = frappe.request.headers.get("X-HIE-AGENT")
	date = parse_param(data.get("date"))
	facility_name = parse_param(data.get("facility_name"))
	issue_status = parse_param(data.get("issue_status", "")).title()
	issue_description = parse_param(data.get("issue_description"))
	resolution_note = parse_param(data.get("resolution_note"))
	debug_mode = parse_param(data.get("debug_mode"), 0)

	# Validate required fields
	required_fields = ["date", "facility_name", "issue_status", "issue_description"]
	missing_fields = [f for f in required_fields if not data.get(f)]

	if missing_fields:
		frappe.local.response["http_status_code"] = 400
		frappe.local.response["error"] = f"Missing required fields."
		return

	if not agent:
		frappe.local.response["http_status_code"] = 401
		frappe.local.response["error"] = "Failed to authorize the request."
		return

	# Check if issue status is valid
	issue_statuses = combine_configurations_status()["compliance_issue_status"]
	if issue_status and issue_status not in [status.title() for status in issue_statuses]:
		frappe.local.response["http_status_code"] = 400
		frappe.local.response["error"] = f"Invalid compliance issue status. Valid Issue Statuses: {issue_statuses}"
		return

	# Check if facility exists
	facility = frappe.get_list("Health Facility", {"name": facility_name}, pluck="name")
	if not facility:
		frappe.local.response["http_status_code"] = 400
		frappe.local.response["error"] = "Provided Facility does not exist. Please try again!"
		return
	facility_name = facility[0]

	# Check for duplicate issue
	existing_issue = frappe.get_list(
		"Compliance Issue",
		filters={"date": date, "facility_name": facility_name, "issue_description": issue_description},
		pluck="name",
	)

	if existing_issue:
		frappe.local.response["http_status_code"] = 409
		frappe.local.response["error"] = f"Compliance issue with id {existing_issue[0]} exist."
		return

	try:
		# Create a new compliance issue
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
def update_issue(**kwargs):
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

	payload = kwargs
	payload.pop("cmd", None)

	if isinstance(payload, str):
		payload = frappe.parse_json(payload)
	compliance_issue_id = parse_param(payload.get("id"))

	date = parse_param(payload.get("date"))
	issue_status = parse_param(payload.get("issue_status"))
	issue_description = parse_param(payload.get("issue_description"))
	resolution_note = parse_param(payload.get("resolution_note"), "")
	agent = frappe.request.headers.get("X-HIE-AGENT")
	debug_mode = parse_param(payload.get("debug_mode"), 0)

	if not compliance_issue_id:
		frappe.local.response["http_status_code"] = 400
		frappe.local.response["error"] = "Compliance Issue ID is required"
		return

	if not issue_description:
		frappe.local.response["http_status_code"] = 400
		frappe.local.response["error"] = "Compliance Issue Description is required"
		return

	issue_statuses = combine_configurations_status().get("compliance_issue_status", [])

	if issue_status and issue_status not in [status.lower() for status in issue_statuses]:
		frappe.local.response["http_status_code"] = 400
		frappe.local.response["error"] = f"Invalid compliance issue status. Valid Issue Statuses: {issue_statuses}"
		return

	if not agent:
		frappe.local.response["http_status_code"] = 401
		frappe.local.response["error"] = "Failed to authorize the request."
		return

	# Validate date is not in the future
	if date and date > frappe.utils.nowdate():
		frappe.local.response["http_status_code"] = 401
		frappe.local.response["error"] = "Date cannot be in the future."
		return

	try:
		compliance_issue = frappe.get_doc("Compliance Issue", name=compliance_issue_id)
		compliance_issue.issue_status = issue_status
		compliance_issue.issue_description = issue_description
		compliance_issue.resolution_note = resolution_note
		compliance_issue.date = date
		compliance_issue.save()
	except frappe.DoesNotExistError:
		frappe.local.response["http_status_code"] = 404
		frappe.local.response["error"] = "Compliance Issue not found."
		return

	response = dict(
		id=compliance_issue_id,
		date=date,
		issue_status=issue_status,
		issue_description=issue_description,
		resolution_note=resolution_note,
	)

	if debug_mode:
		return api_response_formatter(success=True, data=response, status_code=200)

	response = PIIEncryptionDecryption(payload=response, agent=agent).encrypt_payload()
	return api_response_formatter(success=True, data=response, status_code=200)
