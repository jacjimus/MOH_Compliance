# Copyright (c) 2025, Tiberbu and contributors
# For license information, please see license.txt

# import frappe
from frappe.model.document import Document


class ProfessionalRecord(Document):
	def before_save(self):
		names = [self.first_name, self.middle_name, self.last_name]
		self.full_name = " ".join(filter(None, names)).strip()
