# Copyright (c) 2025, Tiberbu and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class LicenseRecords(Document):
	pass
	# def validate(self):
	# 	if not self.facility_affiliations:
	# 		frappe.throw("Please add at least one facility affiliation")

	# 	existing_affiliations = list(self.facility_affiliations)

	# 	affiliations = []
	# 	if self.facility_affiliations:
	# 		for affiliation in self.facility_affiliations:
	# 			facility = frappe.get_doc("Facility Record", affiliation.facility_reference)

	# 			affiliations.append({
	# 				"facility_name": facility.facility_name,
	# 				"facility_reference": facility.hie_facility_id,
	# 				"facility_type": facility.facility_type,
	# 				"keph_level": facility.keph_level,
	# 				"start_date": affiliation.start_date,
	# 				"is_full_time": affiliation.is_full_time
	# 			})

	# 	if len(existing_affiliations) > 0:
	# 		self.facility_affiliations = []
	# 		for affiliation in affiliations:
	# 			self.append("facility_affiliations", {
	# 				"facility_name": affiliation.get("facility_name", None),
	# 				"facility_reference": affiliation.get("facility_reference", None),
	# 				"facility_type": affiliation.get("facility_type", None),
	# 				"keph_level": affiliation.get("keph_level", None),
	# 				"start_date": affiliation.get("start_date", None),
	# 				"is_full_time": bool(affiliation.get("is_full_time", False))
	# 			})
