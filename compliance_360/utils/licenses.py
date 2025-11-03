import frappe
from typing import List, Union, Tuple, TypedDict, Dict, Optional, Any
from enum import Enum
from compliance_360.schemas.facility_license import FacilityLicenseDetail, FacilityLicense
from compliance_360.schemas.health_facility import HealthFacility, HealthFacilityDetail
from compliance_360.schemas.health_professional import HealthProfessionalDetail, HealthProfessional, ProfessionalAffiliation
from compliance_360.schemas.license_record import LicenseRecord, ProfessionalRecord, HealthFacilityRecord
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

def get_license_helper(licenses: List[LicenseRecord], registration_number: str, license_record_type: RecordLicenseType) -> LicenseRecord:
	if not licenses:
		return None

	if license_record_type == RecordLicenseType.FACILITY.value:
		for license in licenses:
			if license.get("facility_record_id") == registration_number:
				return LicenseRecord(**license)

	elif license_record_type == RecordLicenseType.PROFESSIONAL.value:
		for license in licenses:
			if license.get("professional_record_id") == registration_number:
				return LicenseRecord(**license)

	return None

def get_licenses_helper(license_filters: Dict[str, Any], i_licenses: List[Any], i_record: Union[ProfessionalRecord, HealthFacilityRecord], license_record_type: RecordLicenseType) -> List[LicenseRecord]:
	licenses = []

	if i_licenses and len(i_licenses) > 0:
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
			professional_record_id=license_doc.get("professional_record_id", None)
			facility_record_id=license_doc.get("facility_record_id", None)
			pay_status = license_doc.get("payment_status", None)
			category_of_practice = license_doc.get("category_of_practice", None)
			license_fee_paid = license_doc.get("license_fee", None)
			comments = license_doc.get("comments", None)
			professional_registration_number = i_record.get("registration_number", None)

			if license_record_type == RecordLicenseType.PROFESSIONAL.value:
				if "license_reference" in license_filters:
					if license_ref.lower() == license_filters.get("license_reference", None):
						licenses.append(
							LicenseRecord(
								license_number=license_ref,
								license_status=license_status,
								date_of_issuance=date_of_issuance,
								expiry_date=expiry_date,
								license_type=license_type,
								payment_status=pay_status,
								is_archived=is_archived,
								category_of_practice=category_of_practice,
								license_fee_paid=license_fee_paid,
								professional_record_id=professional_record_id,
								comments=comments,
							)
						)
				else:
					licenses.append(
						LicenseRecord(
							license_number=license_ref,
							license_status=license_status,
							date_of_issuance=date_of_issuance,
							expiry_date=expiry_date,
							license_type=license_type,
							payment_status=pay_status,
							is_archived=is_archived,
							category_of_practice=category_of_practice,
							license_fee_paid=license_fee_paid,
							professional_record_id=professional_record_id,
							comments=comments,
						)
					)
			elif license_record_type == RecordLicenseType.FACILITY.value:
				licenses.append(
							LicenseRecord(
								license_number = license_ref,
								license_status = license_status,
								payment_status = pay_status,
								license_type = license_type,
								facility_record_id = facility_record_id,
								category_of_practice = category_of_practice,
								is_archived = is_archived,
								comment = comments
							)
						)



	return licenses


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
	facility_filters = {}


	if "license_reference" in filters:
		license_filters["license_reference"] = filters.get("license_reference", None)

	if "registration_number" in filters:
		professional_filters["registration_number"] = filters.get("registration_number", None)

	if "license_status" in filters:
		professional_filters["license_status"] = filters.get("license_status", None)


	for idx, item in enumerate(items):
		if record_type == RecordLicenseType.FACILITY.value:
			i_record = frappe.get_doc("Facility Record", item)
			i_licenses = i_record.get("facility_licenses", [])

			licenses = get_licenses_helper(license_filters, i_licenses, i_record, RecordLicenseType.FACILITY.value)
			license = get_license_helper(licenses, i_record.get("name", None), RecordLicenseType.FACILITY.value)
			# return (dict(debug=i_record), 0)
			if minimize:
				item_records.append(
					HealthFacility(
						facility_id=i_record.get("hie_facility_id", None),
						facility_name=i_record.get("facility_name", None),
						facility_category=i_record.get("facility_category", None),
						owner=i_record.get("facility_owner", None),
						facility_type=i_record.get("facility_type", None),
						payment_status=license.get("payment_status") if license and "payment_status" in license else None,
						license_status=license.get("license_status") if license and "license_status" in license else None,
						is_archived=bool(license.get("is_archived")) if license and "is_archived" in license else False,
					)
				)
			else:
				item_records.append(
					HealthFacilityDetail(
						facility_id=i_record.get("hie_facility_id", None),
						facility_name=i_record.get("facility_name", None),
						facility_category=i_record.get("facility_category", None),
						owner=i_record.get("facility_owner", None),
						facility_type=i_record.get("facility_type", None),
						payment_status=license.get("payment_status") if license and "payment_status" in license else None,
						license_status=license.get("license_status") if license and "license_status" in license else None,
						is_archived=bool(license.get("is_archived")) if license and "is_archived" in license else False,
						department=i_record.get("department", None),
						keph_level=i_record.get("keph_level", None),
						facility_code=i_record.get("facility_code", None),
				  		numbers_of_beds=i_record.get("numbers_of_beds", None),
						industry=i_record.get("industry", None),
						registration_fee=i_record.get("registration_fee", None),
						expiration_date=i_record.get("expiration_date", None),
						regulatory_body=i_record.get("regulatory_body", None),
						facility_licenses=licenses,
						county=i_record.get("county", None),
						sub_county=i_record.get("sub_county", None),
						ward=i_record.get("ward", None),
						constituency=i_record.get("constituency", None),
						telephone_number=i_record.get("telephone_number", None),
						official_email=i_record.get("official_email", None),
						physical_address=i_record.get("physical_address", None),
						open_late_night=bool(i_record.get("open_late_night", 0)),
						open_whole_day=bool(i_record.get("open_whole_day", 0)),
						open_weekends=bool(i_record.get("open_weekends", 0)),
						open_public_holiday=bool(i_record.get("open_public_holiday", 0))
					)
				)

		if record_type == RecordLicenseType.PROFESSIONAL.value:
			i_record = frappe.get_doc("Professional Record", item)
			i_licenses = i_record.get("licenses", [])

			licenses = get_licenses_helper(license_filters, i_licenses, i_record, RecordLicenseType.PROFESSIONAL.value)
			license = get_license_helper(licenses, i_record.get("name", None), RecordLicenseType.PROFESSIONAL.value)

			if minimize:
				item_records.append(
					HealthProfessional(
						full_name=i_record.get("full_name", None),
						license_number=i_record.get("license_number", None),
						identification_number=i_record.get("identification_number", None),
						registration_number=i_record.get("registration_number", None),
						affiliations=get_professional_affiliations(i_record.get("name")),
						license_type=license.get("license_type") if license and "license_type" in license else None,
						status=license.get("license_status") if license and "license_status" in license else None,
						is_archived=bool(license.get("is_archived")) if license and "is_archived" in license else False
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
						status=license.get("license_status") if license else None,
						registration_number=i_record.get("registration_number", None),
						degree=i_record.get("degree", None),
						institute_of_graduation=i_record.get("institute_of_graduation", None),
						category_of_practice=license.get("category_of_practice") if license else None,
						place_of_practice=license.get("place_of_practice") if license else None,
						affiliations=get_professional_affiliations(i_record.get("name")),
						licenses=licenses,
						active=bool(i_record.get("active", None))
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

	if record_type == RecordLicenseType.PROFESSIONAL.value:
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
