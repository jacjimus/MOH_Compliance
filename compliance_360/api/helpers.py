import frappe
import hashlib
import json

def generate_issue_hash(facility_record_id, reported_date, issue_description, issue_status):
    data = {
            "facility_record_id": facility_record_id or "",
            "reported_date": str(reported_date or ""),
            "issue_description": issue_description or "",
			"issue_status": issue_status or ""
        }
    data_string = json.dumps(data, sort_keys=True)
    return hashlib.sha256(data_string.encode("utf-8")).hexdigest()

def get_facility_details(facility_id):
    if not frappe.db.exists("Facility Record", facility_id):
        frappe.local.response["error"] = "Facility with provided id does not exist."
        frappe.local.response["http_status_code"] = 400
        return
    record = frappe.get_doc("Facility Record", facility_id)
    facility_name = None
    if record:
        facility_name = record.get("facility_name")
    return dict(facility_name = facility_name)
        

