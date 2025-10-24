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

def get_facility_details(facility_record_id, all=False):
	if not frappe.db.exists("Facility Record", facility_record_id):
		frappe.local.response["error"] = "Facility with provided id does not exist."
		frappe.local.response["http_status_code"] = 400
		return
	record = frappe.get_doc("Facility Record", facility_record_id)
	facility_name = None
	if record:
		if(all):
			return dict(
				id = record.name,
				facility_name = record.facility_name,
				facility_classification = record.keph_level,
				facility_type = record.facility_type,
				facility_id = record.hie_facility_id,
				facility_code = record.facility_code,
				registration_number = record.registration_number,
				owner = record.fac_owner,
				telephone_number = record.telephone_number,
				official_email = record.official_email,
				physical_address = record.physical_address,
				county = record.county,
				sub_county = record.sub_county,
				ward = record.ward,
				constituency = record.constituency
			)
		else:
			facility_name = record.get("facility_name")
	return dict(facility_name = facility_name)


