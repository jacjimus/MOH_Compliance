import frappe
from typing import List, Union, Tuple, TypedDict, Dict, Optional
from enum import Enum
from compliance_360.schemas.facility_license import FacilityLicenseDetail, FacilityLicense
from compliance_360.schemas.health_professional import HealthProfessionalDetail, HealthProfessional, ProfessionalAffiliation
from compliance_360.schemas.license_record import LicenseRecord
from compliance_360.utils.common import parse_param


def get_professional_affiliations(health_worker_registration_number):
	professional_affiliations = frappe.get_list("Professional Affiliation", filters={"health_worker": health_worker_registration_number}, fields=["health_facility", "start_date", "employment_type"])

	facility_affiliations = []

	for affiliation in professional_affiliations:
		facility = frappe.get_doc("Facility Record", affiliation.get("health_facility", None))

		facility_affiliations.append(
			ProfessionalAffiliation(
				facility_name=facility.get("facility_name", None),
				facility_type=facility.get("facility_type", None),
				keph_level=facility.get("keph_level", None),
				start_date=affiliation.get("start_date", None),
				is_full_time=bool(1 if affiliation.get("employment_type", "").lower() == "full-time employee" else 0)
			)
		)

	return facility_affiliations

class ItemRecord(TypedDict):
	name: str

class RecordLicenseType(Enum):
	FACILITY = "facility"
	PROFESSIONAL = "professional"

class FacilityLicenseRecord(TypedDict):
	facility_category: Optional[str]
	facility_owner: Optional[str]
	facility_type: Optional[str]

def  get_data_response(**kwargs: dict) -> Tuple[List[Union[FacilityLicenseDetail, HealthProfessionalDetail]], int]:

	items = kwargs.get("items", [])
	record_type = kwargs.get("record_type", RecordLicenseType.FACILITY.value)
	minimize = kwargs.get("minimize", False)
	filters = kwargs.get("filters", {})

	total_count = len(items)
	item_records = []
	record_type = parse_param(record_type)
	license_filters = {}
	professional_filters = {}

	if "license_reference" in filters:
		license_filters["license_reference"] = filters.get("license_reference", None)

	if "registration_number" in filters:
		professional_filters["registration_number"] = filters.get("registration_number", None)

	if "license_status" in filters:
		professional_filters["license_status"] = filters.get("license_status", None)


	for idx, item in enumerate(items):
		licenses = []
		facility_license_records = []
		item_license_details = {}

		if record_type == RecordLicenseType.FACILITY.value:
			i_record = frappe.get_doc("Facility Record", item)
			i_licenses = i_record.get("facility_licenses", [])
			if i_licenses:
				for i, lic in enumerate(i_licenses):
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


					# return (facility, 0)

					facility_license_records.append(
						FacilityLicenseRecord(
							facility_category = facility.get("facility_category", None),
							facility_owner = facility.get("facility_owner", None),
							facility_type = facility.get("facility_type", None)
						)
					)

					licenses.append(
						LicenseRecord(
							license_id = lic_ref,
							license_status = lic_status,
							payment_status = pay_status,
							license_type = lic_type,
							category_of_practice = category,
							is_archived = is_archived,
							comment = comments
						)
					)


					if minimize:
						item_records.append(
							FacilityLicense(
								facility_name=i_record.get("facility_name"),
								category=facility_license_records[i-1].get("category", None),
								owner=facility_license_records[i-1].get("owner", None),
								facility_type=facility_license_records[i-1].get("facility_type", None),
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

			if i_licenses:
				for i, license in enumerate(i_licenses):
					# Extract from License Records
					license_ref = license.get("license_reference")
					license_doc = frappe.get_doc("License Records", license_ref)
					comments = license_doc.get("comments", None)
					license_status = license_doc.get("license_status", None)
					license_type = license_doc.get("license_type", None)
					is_archived = bool(license_doc.get("is_archived", False))
					date_of_issuance = license_doc.get("license_start_date", None)
					expiry_date = license_doc.get("license_end_date", None)
					pay_status = license_doc.get("payment_status", None)
					category_of_practice = license_doc.get("category_of_practice", None)
					license_fee_paid = license_doc.get("license_fee", None)
					comments = license_doc.get("comments", None)
					# facility_affiliations = license_doc.get("facility_affiliations", [])
					# created = license_doc.get("creation")
					# modified = license_doc.get("modified")


					if "license_reference" in license_filters:
						if license_ref.lower() == license_filters.get("license_reference", None):
							licenses.append(
								LicenseRecord(
									license_no=license_ref,
									license_status=license_status,
									date_of_issuance=date_of_issuance,
									expiry_date=expiry_date,
									license_type=license_type,
									payment_status=pay_status,
									is_archived=is_archived,
									category_of_practice=category_of_practice,
									license_fee_paid=license_fee_paid,
									comments=comments,
								)
							)

					else:
						licenses.append(
							LicenseRecord(
								license_no=license_ref,
								license_status=license_status,
								date_of_issuance=date_of_issuance,
								expiry_date=expiry_date,
								license_type=license_type,
								payment_status=pay_status,
								is_archived=is_archived,
								category_of_practice=category_of_practice,
								license_fee_paid=license_fee_paid,
								comments=comments,
							)
						)

					if minimize:
						# if "registration_number" in professional_filters:
						# 	if i_record.get("registration_number", None).lower() == professional_filters.get("registration_number", None):
						# 		item_records.append(
						# 			HealthProfessional(
						# 				full_name=i_record.get("full_name", None),
						# 				license_number=i_record.get("license_number", None),
						# 				identification_number=i_record.get("identification_number", None),
						# 				registration_number=i_record.get("registration_number", None),
						# 				affiliations=get_professional_affiliations(i_record.get("name")),
						# 				license_type=licenses[i-1].get("license_type", None),
						# 				status=licenses[i-1].get("license_status", None),
						# 				is_archived=bool(licenses[i-1].get("is_archived", False))
						# 			)
						# 		)
						# elif "license_status" in professional_filters:
						# 	if i_record.get("license_status", None).lower() == professional_filters.get("license_status", None):
						# 		item_records.append(
						# 			HealthProfessional(
						# 				full_name=i_record.get("full_name", None),
						# 				license_number=i_record.get("license_number", None),
						# 				identification_number=i_record.get("identification_number", None),
						# 				registration_number=i_record.get("registration_number", None),
						# 				affiliations=get_professional_affiliations(i_record.get("name")),
						# 				license_type=licenses[i-1].get("license_type", None),
						# 				status=licenses[i-1].get("license_status", None),
						# 				is_archived=bool(licenses[i-1].get("is_archived", False))
						# 			)
						# 		)
						# else:
						item_records.append(
							HealthProfessional(
								full_name=i_record.get("full_name", None),
								license_number=i_record.get("license_number", None),
								identification_number=i_record.get("identification_number", None),
								registration_number=i_record.get("registration_number", None),
								affiliations=get_professional_affiliations(i_record.get("name")),
								license_type=licenses[i-1].get("license_type", None),
								status=licenses[i-1].get("license_status", None),
								is_archived=bool(licenses[i-1].get("is_archived", False))
							)
						)

					else:

						item_records.append(
							HealthProfessionalDetail(
								full_name=i_record.get("full_name", None),
								email=i_record.get("email_address", None),
								phone=i_record.get("phone_number", None),
								address=i_record.get("postal_address", None),
								identification_type=i_record.get("identification_type", None),
								identification_number=i_record.get("identification_number", None),
								country=i_record.get("country", None),
								nationality=i_record.get("nationality", None),
								county=i_record.get("county", None),
								status=licenses[i-1].get("license_status", None),
								registration_number=i_record.get("registration_number", None),
								degree=i_record.get("degree", None),
								institute_of_graduation=i_record.get("institute_of_graduation", None),
								category_of_practice= licenses[i-1].get("category_of_practice", None),
								place_of_practice=i_record.get("place_of_practice", None),
								affiliations=get_professional_affiliations(i_record.get("name")),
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

		elif filters and "license_number" in  filters:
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
		elif filters and "license_number" in  filters:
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
		elif filters and "identification_number" in  filters:
			items = frappe.get_list(
				"Professional Record",
				fields=["name"],
				filters=filters,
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
