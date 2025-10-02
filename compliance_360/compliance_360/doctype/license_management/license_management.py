# Copyright (c) 2025, Tiberbu and contributors
# For license information, please see license.txt

# import frappe
from frappe.model.document import Document


class LicenseManagement(Document):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		facility_category: DF.Link
		facility_name: DF.Link
		facility_owner: DF.Link
		facility_type: DF.Literal["", "Dispensary", "Health Center", "Medical Clinic", "Medical Center", "Primary Care Hospital", "Secondary Care Hospital"]
		health_professional_payment_status: DF.Literal["", "Paid", "Pending Payment"]
		health_professional_status: DF.Literal["", "In Review", "Approved", "Denied", "Renewal Review", "Info Requested", "Expired"]
		id_number: DF.Data
		license_no: DF.Data
		license_type: DF.Literal["", "Pharmacy", "Psychiatrist", "Obs-Gynecologist", "Dentist", "Medical Officer"]
		payment_status: DF.Literal["", "Paid", "Pending Payment"]
		status: DF.Literal["", "In Review", "Approved", "Denied", "Renewal Review", "Info Requested", "Expired"]
	# end: auto-generated types

	pass
