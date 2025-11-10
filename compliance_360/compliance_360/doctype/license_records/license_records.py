# Copyright (c) 2025, Tiberbu and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

from compliance_360.schemas.license_record import LicenseOwner


class LicenseRecords(Document):
	def validate(self):
		if self.license_grouping and self.license_grouping == LicenseOwner.PROFESSIONAL.value:
			if not self.professional_record_id:
				frappe.throw("Professional record id is required")
				return
		elif self.license_grouping and self.license_grouping == LicenseOwner.FACILITY.value:
			if not self.facility_record_id:
				frappe.throw("Facility record id is required")
				return
