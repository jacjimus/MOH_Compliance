# Copyright (c) 2025, Tiberbu and contributors
# For license information, please see license.txt

# import frappe
from frappe.model.document import Document


class ComplianceIssue(Document):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		date: DF.Date | None
		facility_name: DF.Link | None
		issue_description: DF.Data | None
		issue_id: DF.Data | None
		issue_status: DF.Literal["", "Pending Review", "In Progress", "Resolved"]
		resolution_note: DF.SmallText | None
	# end: auto-generated types

	
	def before_save(self):
		self.issue_id = self.name
