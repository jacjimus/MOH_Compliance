# Copyright (c) 2025, Tiberbu and contributors
# For license information, please see license.txt

# import frappe
from frappe.model.document import Document


class FacilityLicense(Document):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from compliance_360.compliance_360.doctype.license_record.license_record import LicenseRecord
		from frappe.types import DF

		facility_licenses: DF.Table[LicenseRecord]
		facility_name: DF.Data | None
		hie_facility_id: DF.Data | None
	# end: auto-generated types

	pass
