# Copyright (c) 2025, Tiberbu and contributors
# For license information, please see license.txt

# import frappe
from frappe.model.document import Document


class FacilityAdmin(Document):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		full_name: DF.Link
	# end: auto-generated types

	pass
