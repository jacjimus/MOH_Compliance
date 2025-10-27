import frappe
from typing import List, Union, Tuple, TypedDict, Dict
from enum import Enum
from compliance_360.schemas.facility_license import FacilityLicenseDetail, FacilityLicense
from compliance_360.schemas.professional_license import ProfessionalLicenseDetail, ProfessionalLicense
from compliance_360.schemas.license_record import LicenseRecord
from compliance_360.utils.common import parse_param

class ItemRecord(TypedDict):
	name: str

class RecordLicenseType(Enum):
	FACILITY = "facility"
	PROFESSIONAL = "professional"

class ProfessionalAffiliation(TypedDict):
	facility_name: str
	facility_type: str
	keph_level: str
	start_date: str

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
					comments = lic_doc.get("comments", None)
					lic_status = lic_doc.get("license_status", None)
					category = lic_doc.get("category_of_practice", None)
					lic_type = lic_doc.get("license_type", None)
					pay_status = lic_doc.get("payment_status", None)
					facility_record_id = lic_doc.get("facility_record_id", None)
					is_archived = bool(lic_doc.get("is_archived", None))
					# created = lic_doc.get("creation")
					# modified = lic_doc.get("modified")

					facility = frappe.get_doc("Facility Record", facility_record_id)
					facility_category = facility.get("facility_category", None)
					facility_owner = facility.get("facility_owner", None)
					facility_type = facility.get("facility_type", None)

					licenses.append(
						LicenseRecord(
							license_id = lic_ref,
							license_status = lic_status,
							payment_status = pay_status,
							license_type = lic_type,
							category_of_practice = category,
							is_archived = is_archived,
							comment = comments
						).model_dump()
					)


			if minimize:
				item_records.append(
					FacilityLicense(
					facility_name=i_record.get("facility_name"),
					category=facility_category,
					owner=facility_owner,
					facility_type=facility_type,
					payment_status=licenses[idx-1].get("payment_status", None),
					status=licenses[idx-1].get("license_status", None),
					is_archived=licenses[idx-1].get("is_archived", False)
					)
				)
			else:
				item_records.append(
					FacilityLicenseDetail(
					facility_id=i_record.get("hie_facility_id"),
					facility_name=i_record.get("fa	cility_name"),
					facility_licenses=licenses
					)
				)

		if record_type == RecordLicenseType.PROFESSIONAL.value:
			i_record = frappe.get_doc("Professional Record", item)
			i_licenses = i_record.get("licenses", [])

			professional_affiliations = []
			if i_licenses:
				for lic in i_licenses:
					# Extract from License Records
					lic_ref = lic.get("license_reference")
					lic_doc = frappe.get_doc("License Records", lic_ref)
					comments = lic_doc.get("comments", None)
					lic_status = lic_doc.get("license_status", None)
					lic_type = lic_doc.get("license_type", None)
					is_archived = bool(lic_doc.get("is_archived", False))
					facility_affiliations = lic_doc.get("facility_affiliations", [])
					# pay_status = lic_doc.get("payment_status", None)
					# category = lic_doc.get("category_of_practice", None)
					# created = lic_doc.get("creation")
					# modified = lic_doc.get("modified")


					for affiliation in facility_affiliations:
						professional_affiliations.append(
							ProfessionalAffiliation(
								facility_name=affiliation.get("facility_name", None),
								facility_type=affiliation.get("facility_type", None),
								keph_level=affiliation.get("keph_level", None),
								start_date=affiliation.get("start_date", None),
							)
						)

					licenses.append(
						LicenseRecord(
							license_id = lic_ref,
							license_status = lic_status,
							lic_doc=lic_doc,
							affiliations=professional_affiliations,
							license_type = lic_type,
							is_archived = is_archived,
							# payment_status = pay_status,
							# category_of_practice = category,
							comment = comments
						).model_dump()
					)

			if minimize:
				# item_records.append(licenses[idx-1])
				recent_facility_affiliation = ProfessionalAffiliation(
					facility_name=licenses[idx-1].get("affiliations", [None])[0].get("facility_name", None),
					facility_type=licenses[idx-1].get("affiliations", [None])[0].get("facility_type", None),
					keph_level=licenses[idx-1].get("affiliations", [None])[0].get("keph_level", None),
					start_date=licenses[idx-1].get("affiliations", [None])[0].get("start_date", "3/07/2025")
				)

				item_records.append(
				ProfessionalLicense(
							full_name=i_record.get("full_name", None),
							license_number=i_record.get("license_number", None),
							identification_number=i_record.get("identification_number", None),
							license_type=licenses[idx-1].get("license_type", None),
							affiliations=licenses[idx-1].get("affiliations", None), #recent_facility_affiliation,
							status=licenses[idx-1].get("license_status", None),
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

		# Filter Facility Record by license status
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

		# Filter Facility Record by license type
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
		# Filter Facility Record by is_archived
		elif filters and "is_archived" in  filters:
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
		# Filter Professional Record by license status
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
		# Filter Professional Record by license type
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
		# Filter Professional Record by license is_archived
		elif filters and "is_archived" in filters:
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
