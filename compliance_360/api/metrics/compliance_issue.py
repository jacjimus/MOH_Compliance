import frappe
from frappe.utils import now_datetime, add_days
from compliance_360.schemas.metrics import CardMetrics, ComplianceCardMetrics
from compliance_360.utils.apply_encryption import PIIEncryptionDecryption
from compliance_360.schemas.format_response import api_response_formatter

@frappe.whitelist()
def dashboard_metrics(**kwargs):
    kwargs.pop("cmd", None)
    period = kwargs.get("period") # weekly (last 7 days), monthly (last 30 days)
    agent = frappe.request.headers.get("X-HIE-AGENT")
    debug_mode = int(kwargs.get("debug_mode", 0))

    facility_issues = frappe.get_list(
        "Compliance Issue", 
        filters = {
            "facility_record_id":["is", "set"]
                }
        )
    total_facility_issues = 0
    if facility_issues:
        total_facility_issues = len(facility_issues)

    if period:
        period = period.lower()
        
    # Value trends
    if period == "weekly":
        days = 7
    else:
        days = 30
        period = "monthly"
    try:
        # Time ranges
        now = now_datetime()
        current_start = add_days(now, -days)
        previous_start = add_days(current_start, -days)

        # Current issues
        current_issues = frappe.get_list("Compliance Issue", filters = {
            "facility_record_id":["is", "set"],
            "creation": [">=", current_start],
            "creation": ["<=", now]
        })
        current_issues_count = len(current_issues)

        # Previous Issues
        previous_issues = frappe.get_list("Compliance Issue", filters = {
            "facility_record_id":["is", "set"],
            "creation": [">=", previous_start],
            "creation": ["<=", current_start]
        })
        previous_issues_count = len(previous_issues)

        overall_trend_dir, overall_trend_change = compute_trend(current=current_issues_count, previous=previous_issues_count)

        # Resolved - created & resolved
        total_resolved = len(frappe.get_list("Compliance Issue", {
            "facility_record_id":["is", "set"],
            "issue_status": "Resolved"
        }))
        current_resolved = len(frappe.get_list("Compliance Issue", {
            "facility_record_id":["is", "set"],
            "issue_status": "Resolved",
            "creation": [">=", current_start]
        }))
        previous_resolved = len(frappe.get_list("Compliance Issue", {
            "facility_record_id":["is", "set"],
            "issue_status": "Resolved",
            "creation": [">=", previous_start],
            "creation": ["<", current_start],
        }))


        resolved_trend_dir, resolved_trend_change = compute_trend(current=current_resolved, previous=previous_resolved)

        # In Review - Created and Pending Review
        total_in_review = len(frappe.get_list("Compliance Issue", {
            "facility_record_id":["is", "set"],
            "issue_status": "Pending Review"
        }))
        current_in_review = len(frappe.get_list("Compliance Issue", {
            "facility_record_id":["is", "set"],
            "issue_status": "Pending Review",
            "creation": [">=", current_start]
        }))
        previous_in_review = len(frappe.get_list("Compliance Issue", {
            "facility_record_id":["is", "set"],
            "issue_status": "Pending Review",
            "creation": [">=", previous_start],
            "creation": ["<", current_start],
        }))


        in_review_trend_dir, in_review_trend_change = compute_trend(current=current_in_review, previous=previous_in_review)

        
        total_card_issues = CardMetrics(
            total = total_facility_issues,
            trend_direction = overall_trend_dir,
            trend_value = overall_trend_change
        )

        resolved_issues = CardMetrics(
            total = total_resolved,
            trend_direction = resolved_trend_dir,
            trend_value = resolved_trend_change
        )
        in_review_issues = CardMetrics(
            total = total_in_review,
            trend_direction = in_review_trend_dir,
            trend_value = in_review_trend_change
        )

        response = ComplianceCardMetrics(
            overall = total_card_issues,
            resolved = resolved_issues,
            pending_review = in_review_issues
        ).model_dump()

        if not debug_mode:
            if not agent:
                frappe.local.response["http_status_code"] = 401
                frappe.local.response["error"] = "Failed to authorize the request."
                return
            return api_response_formatter(
                success= True,
                data = PIIEncryptionDecryption(payload=response, agent=agent).encrypt_payload(),
                status_code=200)
        return api_response_formatter(
            success=True,
            data=response,
            status_code=200
        )
    except Exception:
        frappe.local.respose["http_status_code"] = 500
        frappe.local.response["error"] = "Unexpected error occurred. Please try again."
        return

def compute_trend(current, previous):
    if previous == 0:
        return "neutral", 0.0
    change = ((current - previous) / previous) * 100
    direction = "positive" if change > 0 else "negative" if change < 0 else "neutral"
    return direction, round(change, 1)