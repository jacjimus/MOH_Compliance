import frappe
from typing import List, Union, Tuple, TypedDict
from enum import Enum
from compliance_360.schemas.facility_license import FacilityLicenseDetail
from compliance_360.schemas.professional_license import ProfessionalLicenseDetail, ProfessionalLicense
from compliance_360.schemas.license_record import LicenseRecord

class ItemRecord(TypedDict):
	name: str

class RecordType(Enum):
	FACILITY = "Facility"
	PROFESSIONAL = "Professional"
LicenseRecord
def  get_data_response(items: List[ItemRecord], record_type: RecordType, minimize: bool = False) -> Tuple[List[Union[FacilityLicenseDetail, ProfessionalLicenseDetail]], int]:
	total_count = len(items)

	item_records = []

	for i in items:
		licenses = []
		item_license_details = {}

		if record_type == RecordType.FACILITY:
			i_record = frappe.get_doc("Facility License", i)
			i_licenses = i_record.get("facility_licenses", [])
			if i_licenses:
				for lic in i_licenses:
					# Extract from License Records
					lic_ref = lic.get("license_reference")
					lic_doc = frappe.get_doc("License Records", lic_ref)

					comments = lic_doc.get("comments", "")
					lic_status = lic_doc.get("license_status", "")
					category = lic_doc.get("category_of_practice", "")
					lic_type = lic_doc.get("license_type", "")
					pay_status = lic_doc.get("payment_status", "")
					# created = lic_doc.get("creation")
					# modified = lic_doc.get("modified")

					licenses.append(
						LicenseRecord(
							license_id = lic_ref,
							license_status = lic_status,
							payment_status = pay_status,
							license_type = lic_type,
							category_of_practice = category,
							comment = comments
						).model_dump()
					)

			item_records.append(
				FacilityLicenseDetail(
				# id=i_record.get("id"),
				hie_facility_id=i_record.get("hie_facility_id"),
				facility_name=i_record.get("facility_name"),
				facility_licenses=licenses
				)
			)
		else:
			i_record = frappe.get_doc("Professional License", i)
			i_licenses = i_record.get("licenses", [])
			if i_licenses:
				for lic in i_licenses:
					# Extract from License Records
					lic_ref = lic.get("license_reference")
					lic_doc = frappe.get_doc("License Records", lic_ref)

					comments = lic_doc.get("comments", "")
					lic_status = lic_doc.get("license_status", "")
					category = lic_doc.get("category_of_practice", "")
					lic_type = lic_doc.get("license_type", "")
					pay_status = lic_doc.get("payment_status", "")
					# created = lic_doc.get("creation")
					# modified = lic_doc.get("modified")

					licenses.append(
						LicenseRecord(
							license_id = lic_ref,
							license_status = lic_status,
							payment_status = pay_status,
							license_type = lic_type,
							category_of_practice = category,
							comment = comments
						).model_dump()
					)

			if minimize:
				item_records.append(
				ProfessionalLicense(
							license_number=i_record.get("license_number", None),
							identification_type=i_record.get("identification_number", None),
							identification_number=i_record.get("identification_type", None),
						)
				)
			else:
				item_records.append(
				ProfessionalLicenseDetail(
							license_number=i_record.get("license_number", None),
							identification_type=i_record.get("identification_type", None),
							identification_number=i_record.get("identification_number", None),
							first_name=i_record.get("first_name", None),
							middle_name=i_record.get("middle_name", None),
							last_name=i_record.get("last_name", None),
							date_of_birth=i_record.get("date_of_birth", None),
							gender=i_record.get("gender", None),
							licenses=licenses
						)
				)

	return (item_records, total_count)


def get_data(**kwargs: dict) -> List[ItemRecord]:
	record_type = kwargs.get("record_type", RecordType.FACILITY)
	filters = kwargs.get("filters", {})
	start = kwargs.get("start", 0)
	page_size = kwargs.get("page_size", 10)
	minimize = kwargs.get("minimize", False)

	items = []
	if record_type == RecordType.FACILITY:
		items = frappe.get_list(
				"Facility License",
				fields=["name"],
				filters=filters,
				limit_start=start,
				limit_page_length=page_size,
			)
	else:
		items = frappe.get_list(
				"Professional License",
				fields=["name"],
				filters=filters,
				limit_start=start,
				limit_page_length=page_size,
			)
	return items
