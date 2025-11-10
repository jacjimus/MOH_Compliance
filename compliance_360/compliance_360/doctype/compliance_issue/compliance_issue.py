# Copyright (c) 2025, Tiberbu and contributors
# For license information, please see license.txt

import hashlib
import json

import frappe
from frappe.model.document import Document


class ComplianceIssue(Document):
	def before_save(self):
		self.issue_id = self.name
