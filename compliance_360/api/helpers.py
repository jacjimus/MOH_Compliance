import frappe
import hashlib
import json

from datetime import datetime

from compliance_360.schemas.compliance_issue import ComplianceIssue, ComplianceIssueMax, TrailLog

def generate_issue_hash(facility_record_id, reported_date, issue_description, issue_status):
	data = {
			"facility_record_id": facility_record_id or "",
			"reported_date": str(reported_date or ""),
			"issue_description": issue_description or "",
			"issue_status": issue_status or ""
		}
	data_string = json.dumps(data, sort_keys=True)
	return hashlib.sha256(data_string.encode("utf-8")).hexdigest()

class ComplianceIssuesHelper:

	def __init__(self, issues = None, facility_id = None):
		self.compliance_issues = issues
		self.facility_id = facility_id
	def extract_facility_name(self):
		facility_name = None
		if not frappe.db.exists("Facility Record", self.facility_id):
			facility_name = facility_name
			return
		record = frappe.get_doc("Facility Record", self.facility_id)
		facility_name = record.get("facility_name")
		return facility_name

	def extract_compliance_details(self, all = False):
		issue_id = None
		reported_date = None
		facility_id = None
		facility_name = None
		issue_description = None
		issue_type = None
		issue_status = None
		resolution_note = None
		issue_action = None
		issue_penalty = None
		non_compliance_type = None
		notification_channel = None

		# Additional details
		facility_classification = None
		facility_type = None
		facility_category = None
		facility_code = None
		registration_number = None
		owner = None
		telephone_number = None
		official_email = None
		physical_address = None
		county = None
		sub_county = None
		ward = None
		constituency = None

		response = []
		for issue in self.compliance_issues:
			issue_id = issue.get("name")
			reported_date = issue.get("reported_date")
			issue_description = issue.get("issue_description")
			issue_status = issue.get("issue_status")
			issue_type = issue.get("issue_type")
			resolution_note = issue.get("resolution_note")

			non_compliance_type = issue.get("non_compliance_type")
			notification_channel = issue.get("reporting_channel")
			issue_action = issue.get("issue_action", "")
			issue_penalty = issue.get("penalty_fee", "")

			facility_id = issue.get("facility_record_id")

			# Logs
			created_by = issue.get("owner")
			created_on = issue.get("creation", "")
			modified_by = issue.get("modified_by", "")
			modified_on = issue.get("modified", "")

			if facility_id:
				# Extract facility name information
				if not frappe.db.exists("Facility Record", facility_id):
					facility_name = facility_name
					continue
				record = frappe.get_doc("Facility Record", facility_id)
				facility_name = record.get("facility_name")

				facility_classification = record.get("keph_level")
				facility_type = record.get("facility_type")
				facility_category = record.get("facility_category")
				facility_code = record.get("facility_code")
				registration_number = record.get("registration_number")
				owner = record.get("fac_owner")
				telephone_number = record.get("telephone_number")
				official_email = record.get("official_email")
				physical_address = record.get("physical_address")
				county = record.get("county")
				sub_county = record.get("sub_county")
				ward = record.get("ward")
				constituency = record.get("constituency")

			if all:
				response.append(
					ComplianceIssueMax(
						id = issue_id,
						reported_date = reported_date,
						issue_description = issue_description,
						issue_status = issue_status,
						issue_type = issue_type,
						resolution_note = resolution_note,
						non_compliance_type = non_compliance_type,
						notification_channel = notification_channel,
						action = issue_action,
						penalty = issue_penalty,
						facility_id = facility_id,
						facility_name = facility_name,
						facility_classification = facility_classification,
						facility_type = facility_type,
						facility_category = facility_category,
						facility_code = facility_code,
						registration_number = registration_number,
						owner = owner,
						telephone_number = telephone_number,
						official_email = official_email,
						physical_address = physical_address,
						county = county,
						sub_county = sub_county,
						ward = ward,
						constituency = constituency,

						logs = TrailLog(
							created_by = created_by,
							created_on = created_on,
							modified_by = modified_by,
							modified_on = modified_on
						).model_dump()
					).model_dump()
				)

			else:
				response.append(
				ComplianceIssue(
					id = issue_id,
					reported_date = reported_date,
					issue_description = issue_description,
					issue_status = issue_status,
					resolution_note = resolution_note,
					facility_id = facility_id,
					facility_name = facility_name
				).model_dump()
			)
		return response