import frappe
from typing import List, Union, Tuple, TypedDict, Dict
from enum import Enum
from compliance_360.schemas.facility_license import FacilityLicenseDetail
from compliance_360.schemas.professional_license import ProfessionalLicenseDetail, ProfessionalLicense
from compliance_360.schemas.license_record import LicenseRecord
from compliance_360.utils.common import parse_param

class ItemRecord(TypedDict):
	name: str

class RecordLicenseType(Enum):
	FACILITY = "facility"
	PROFESSIONAL = "professional"



def  get_data_response(**kwargs: dict) -> Tuple[List[Union[FacilityLicenseDetail, ProfessionalLicenseDetail]], int]:

	items = kwargs.get("items", [])
	record_type = kwargs.get("record_type", RecordLicenseType.FACILITY.value)
	minimize = kwargs.get("minimize", False)
	total_count = len(items)
	item_records = []
	record_type = parse_param(record_type)
	license_filters = {}

	# if "license_status" in filters:
	# 	license_filters["license_status"] = filters.get("license_status", None)

	for idx, item in enumerate(items):
		licenses = []
		item_license_details = {}

		if record_type == RecordLicenseType.FACILITY.value:
			i_record = frappe.get_doc("Facility Record", item)
			i_licenses = i_record.get("facility_licenses", [])
			if i_licenses:
				for lic in i_licenses:
					# Extract from License Records
					lic_ref = lic.get("license_reference")
					# license_filters["name"] = lic_ref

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
				facility_id=i_record.get("hie_facility_id"),
				facility_name=i_record.get("facility_name"),
				facility_licenses=licenses
				)
			)
		else:
			i_record = frappe.get_doc("Professional Record", item)
			i_licenses = i_record.get("licenses", [])

			if i_licenses:
				for lic in i_licenses:
					# Extract from License Records
					lic_ref = lic.get("license_reference")
					# license_filters["name"] = lic_ref

					lic_doc = frappe.get_doc("License Records", lic_ref)
					comments = lic_doc.get("comments", "")
					lic_status = lic_doc.get("license_status", "")
					category = lic_doc.get("category_of_practice", "")
					lic_type = lic_doc.get("license_type", "")
					pay_status = lic_doc.get("payment_status", "")
					is_archived = lic_doc.get("is_archived", False)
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
				# item_records.append(licenses[idx-1].get("license_status", None))
				item_records.append(
				ProfessionalLicense(
							license_number=i_record.get("license_number", None),
							identification_number=i_record.get("identification_type", None),
							license_type=licenses[idx-1].get("license_type", None),
							payment_status=licenses[idx-1].get("payment_status", None),
							license_status=licenses[idx-1].get("license_status", None),
							is_archived=licenses[idx-1].get("is_archived", False)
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
	record_type = parse_param(kwargs.get("record_type"), RecordLicenseType.FACILITY)
	filters = kwargs.get("filters", {})
	start = kwargs.get("start", 0)
	page_size = kwargs.get("page_size", 10)
	minimize = kwargs.get("minimize", False)

	items = []
	if record_type == RecordLicenseType.FACILITY.value:


		if filters and "license_status" in filters:
			facility_ids = frappe.get_list(
				"License Records",
				fields=["facility_record_id"],
				filters=filters
				)

			# items = license_refs
			items = frappe.get_list(
				"Facility Record",
				fields=["name"],
				filters={"hie_facility_id": ("in", [i.get("facility_record_id", None) for i in facility_ids])},
				limit_start=start,
				limit_page_length=page_size,
			)

		elif filters and "license_type" in  filters:
			facility_ids = frappe.get_list(
				"License Records",
				fields=["facility_record_id"],
				filters=filters
				)

			items = frappe.get_list(
				"Facility Record",
				fields=["name"],
				filters={"hie_facility_id": ("in", [i.get("facility_record_id", None) for i in facility_ids])},
				limit_start=start,
				limit_page_length=page_size,
			)

		else:
			items = frappe.get_list(
				"Facility Record",
				fields=["name"],
				filters=filters,
				limit_start=start,
				limit_page_length=page_size,
			)
	else:
		if filters and "license_status" in filters:
			professional_ids = frappe.get_list(
				"License Records",
				fields=["professional_record_id"],
				filters=filters
				)

			items = frappe.get_list(
				"Professional Record",
				fields=["name"],
				filters={"name": ("in", [i.get("professional_record_id", None) for i in professional_ids])},
				limit_start=start,
				limit_page_length=page_size,
			)
		elif filters and "license_type" in  filters:
			professional_ids = frappe.get_list(
				"License Records",
				fields=["professional_record_id"],
				filters=filters
				)

			items = frappe.get_list(
				"Professional Record",
				fields=["name"],
				filters={"name": ("in", [i.get("professional_record_id", None) for i in professional_ids])},
				limit_start=start,
				limit_page_length=page_size,
			)
		else:
			items = frappe.get_list(
					"Professional Record",
					fields=["name"],
					filters=filters,
					limit_start=start,
					limit_page_length=page_size,
				)
	return items
