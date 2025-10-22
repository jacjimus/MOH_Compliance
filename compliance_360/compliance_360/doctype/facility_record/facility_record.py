# Copyright (c) 2025, Tiberbu and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

class FacilityRecord(Document):

	def before_save(self):
		self.hie_facility_id = self.name
		self.facility_name = self.facility_name.upper()

	def validate(self):
		for row in self.get("facility_records") or []:
			if row.license_reference:
				status = frappe.db.get_value("License Records", row.license_reference, "license_status")
				if status:
					row.license_status = status

