import json
from datetime import date, datetime, timedelta, timezone
from enum import Enum
from typing import Any, TypedDict

import frappe
from frappe.desk.reportview import execute

from compliance_360.api.metrics.compliance_issue import compute_trend
from compliance_360.schemas.facility_license import FacilityLicenseDetail
from compliance_360.schemas.health_facility import HealthFacility, HealthFacilityDetail
from compliance_360.schemas.health_professional import (
	HealthProfessional,
	HealthProfessionalDetail,
	ProfessionalAffiliation,
)
from compliance_360.schemas.license_record import (
	HealthFacilityRecord,
	LicenseRecord,
	LicenseStatusEnum,
	ProfessionalRecord,
)
from compliance_360.utils.common import parse_param


def get_professional_affiliations(health_worker_registration_number):
	professional_affiliations = frappe.get_list(
		"Professional Affiliation",
		filters={"health_worker": health_worker_registration_number},
		fields=["health_facility", "start_date", "employment_type"],
	)

	facility_affiliations = []

	for affiliation in professional_affiliations:
		facility = frappe.get_doc("Facility Record", affiliation.get("health_facility", None))

		facility_affiliations.append(
			ProfessionalAffiliation(
				facility_name=facility.get("facility_name", None),
				facility_type=facility.get("facility_type", None),
				keph_level=facility.get("keph_level", None),
				start_date=affiliation.get("start_date", None).isoformat()
				if isinstance(affiliation.get("start_date", None), date | datetime)
				else None,
				is_full_time=bool(1 if affiliation.get("employment_type", "") == "full-time employee" else 0),
			)
		)

	return facility_affiliations


class ItemRecord(TypedDict):
	name: str


class RecordLicenseType(Enum):
	FACILITY = "facility"
	FACILITY_CATEGORY = "Health Facility"
	PROFESSIONAL = "professional"
	PROFESSIONAL_CATEGORY = "Health Professional"


class FacilityLicenseRecord(TypedDict):
	facility_category: str | None
	facility_owner: str | None
	facility_type: str | None


def get_license_helper(
	licenses: list[LicenseRecord], registration_number: str, license_record_type: RecordLicenseType
) -> LicenseRecord:
	if not licenses:
		return None

	if license_record_type == RecordLicenseType.FACILITY.value:
		for license in licenses:
			if license.get("facility_registration_number") == registration_number:
				return LicenseRecord(**license)

	elif license_record_type == RecordLicenseType.PROFESSIONAL.value:
		for license in licenses:
			if license.get("professional_record_id") == registration_number and license.get("is_active"):
				return LicenseRecord(**license)


def get_licenses_helper(
	license_filters: dict[str, Any],
	i_licenses: list[Any],
	i_record: ProfessionalRecord | HealthFacilityRecord,
	license_record_type: RecordLicenseType,
) -> list[LicenseRecord]:
	licenses = []

	if i_licenses and len(i_licenses) > 0:
		for _i, license in enumerate(i_licenses):
			# Extract from License Records
			license_ref = license.get("license_reference")
			license_doc = frappe.get_doc("License Records", license_ref)
			comments = license_doc.get("comments", None)
			license_status = license_doc.get("license_status", None)
			license_type = license_doc.get("license_type", None)
			is_archived = bool(license_doc.get("is_archived", False))
			is_active = bool(license_doc.get("is_active", False))
			date_of_issuance = license_doc.get("license_start_date", None)
			expiry_date = license_doc.get("license_end_date", None)
			professional_record_id = license_doc.get("professional_record_id", None)
			facility_record_id = license_doc.get("facility_record_id", None)
			pay_status = license_doc.get("payment_status", None)
			category_of_practice = license_doc.get("category_of_practice", None)
			license_fee_paid = license_doc.get("license_fee", None)
			comments = license_doc.get("comments", None)
			i_record.get("registration_number", None)

			if license_record_type == RecordLicenseType.PROFESSIONAL.value:
				if "license_reference" in license_filters:
					if license_ref == license_filters.get("license_reference", None):
						licenses.append(
							LicenseRecord(
								license_number=license_ref,
								license_status=license_status,
								date_of_issuance=date_of_issuance,
								expiry_date=expiry_date,
								license_type=license_type,
								payment_status=pay_status,
								is_archived=is_archived,
								is_active=is_active,
								category_of_practice=category_of_practice,
								license_fee_paid=license_fee_paid,
								professional_record_id=professional_record_id,
								comments=comments,
							)
						)
				else:
					# county = frappe.get_value("Facility Record", facility_record_id, "county")
					licenses.append(
						LicenseRecord(
							license_number=license_ref,
							license_status=license_status,
							date_of_issuance=date_of_issuance,
							expiry_date=expiry_date,
							license_type=license_type,
							payment_status=pay_status,
							is_archived=is_archived,
							is_active=is_active,
							# county=county,
							category_of_practice=category_of_practice,
							license_fee_paid=license_fee_paid,
							professional_record_id=professional_record_id,
							comments=comments,
						)
					)
			elif license_record_type == RecordLicenseType.FACILITY.value:
				facility_category = frappe.get_value(
					"Facility Record", facility_record_id, "facility_category"
				)
				licenses.append(
					FacilityLicenseDetail(
						license_number=license_ref,
						facility_registration_number=facility_record_id,
						category=facility_category,
						license_type=license_type,
						date_of_issuance=date_of_issuance,
						date_of_expiry=expiry_date,
						payment_status=pay_status,
						is_archived=is_archived,
						status=license_status,
					).model_dump()
				)

	return licenses


def get_data_response(**kwargs: dict) -> tuple[list[any], int]:
	items = kwargs.get("items", [])
	record_type = kwargs.get("record_type", RecordLicenseType.FACILITY.value)
	minimize = kwargs.get("minimize", False)
	filters = kwargs.get("filters", {})

	total_total = kwargs.get("total_count", 0)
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

	for _idx, item in enumerate(items):
		if record_type == RecordLicenseType.FACILITY.value:
			i_record = frappe.get_doc("Facility Record", item)
			i_licenses = i_record.get("facility_licenses", [])

			licenses = get_licenses_helper(
				license_filters, i_licenses, i_record, RecordLicenseType.FACILITY.value
			)
			license = get_license_helper(
				licenses, i_record.get("name", None), RecordLicenseType.FACILITY.value
			)

			if minimize:
				item_records.append(
					HealthFacility(
						registration_number=i_record.get("name", None),
						facility_name=i_record.get("facility_name", None),
						facility_category=i_record.get("facility_category", None),
						owner=i_record.get("facility_owner", None),
						facility_type=i_record.get("facility_type", None),
						license_status=license.get("status") if license and "status" in license else None,
						is_archived=bool(license.get("is_archived"))
						if license and "is_archived" in license
						else False,
					)
				)
			else:
				item_records.append(
					HealthFacilityDetail(
						registration_number=i_record.get("name", None),
						facility_name=i_record.get("facility_name", None),
						facility_category=i_record.get("facility_category", None),
						owner=i_record.get("facility_owner", None),
						facility_type=i_record.get("facility_type", None),
						license_status=license.get("status") if license and "status" in license else None,
						is_archived=bool(license.get("is_archived"))
						if license and "is_archived" in license
						else False,
						department=i_record.get("department", None),
						keph_level=i_record.get("keph_level", None),
						facility_code=i_record.get("facility_code", None),
						hie_facility_id=i_record.get("hie_facility_id", None),
						number_of_beds=int(i_record.get("number_of_beds", 0))
						if i_record.get("number_of_beds", None)
						else None,
						industry=i_record.get("industry", None),
						registration_fee=i_record.get("registration_fee", None),
						expiration_date=i_record.get("expiry_date", None).isoformat()
						if isinstance(i_record.get("expiry_date", None), datetime | date)
						else None,
						regulatory_body=i_record.get("regulatory_body", None),
						facility_licenses=licenses,
						totaly=i_record.get("totaly", None),
						sub_totaly=i_record.get("sub_totaly", None),
						ward=i_record.get("ward", None),
						constituency=i_record.get("constituency", None),
						telephone_number=i_record.get("telephone_number", None),
						official_email=i_record.get("official_email", None),
						physical_address=i_record.get("physical_address", None),
						open_late_night=bool(i_record.get("open_late_night", 0)),
						open_whole_day=bool(i_record.get("open_whole_day", 0)),
						open_weekends=bool(i_record.get("open_weekends", 0)),
						open_public_holiday=bool(i_record.get("open_public_holiday", 0)),
					)
				)

		if record_type == RecordLicenseType.PROFESSIONAL.value:
			i_record = frappe.get_doc("Professional Record", item)

			i_licenses = i_record.get("licenses", [])

			licenses = get_licenses_helper(
				license_filters, i_licenses, i_record, RecordLicenseType.PROFESSIONAL.value
			)
			license = get_license_helper(
				licenses, i_record.get("name", None), RecordLicenseType.PROFESSIONAL.value
			)

			category_of_practice = (
				license.get("category_of_practice", None)
				if license and license.get("category_of_practice", None)
				else i_record.get("type_of_practice", None)
			)

			if minimize:
				item_records.append(
					HealthProfessional(
						full_name=i_record.get("full_name", None),
						registration_number=i_record.get("registration_number", None),
						category_of_practice=category_of_practice,  # Should be category of practice of active license if not fallback to type of practice
						affiliations=get_professional_affiliations(i_record.get("name")),
						status=license.get("license_status")
						if license and "license_status" in license
						else None,
						# is_archived=bool(license.get("is_archived"))
						# if license and "is_archived" in license
						# else False,
					)
				)

			else:
				item_records.append(
					HealthProfessionalDetail(
						# dict(
						# 	i_record=i_record,
						# 	license=license,
						# 	licenses=licenses,
						# )
						full_name=i_record.get("full_name", None),
						email=i_record.get("email_address", None),
						category_of_practice=category_of_practice,
						phone=i_record.get("phone_number", None),
						license_number=license.get("license_number", None)
						if license and "license_number" in license
						else None,
						license_type=license.get("license_type")
						if license and "license_type" in license
						else None,
						county=i_record.get("county", None),
						address=i_record.get("postal_address", None),
						identification_type=i_record.get("identification_type", None),
						identification_number=i_record.get("identification_number", None),
						totalry=i_record.get("totalry", None),  # @James Why do we have this field?
						nationality=i_record.get("nationality", None),
						totaly=i_record.get("totaly", None),  # @James Why do we have this field?
						status=license.get("license_status")
						if license and "license_status" in license
						else None,
						registration_number=i_record.get("registration_number", None),
						degree=i_record.get("degree", None),
						institute_of_graduation=i_record.get("institute_of_graduation", None),
						place_of_practice=i_record.get("place_of_practice", None),
						affiliations=get_professional_affiliations(i_record.get("name")),
						licenses=licenses,
						active=bool(i_record.get("active", None)),
					)
				)

	return (item_records, total_total)


def get_data(**kwargs: dict) -> tuple[list[ItemRecord], int]:
	record_type = parse_param(kwargs.get("record_type"), RecordLicenseType.FACILITY)
	filters = kwargs.get("filters", {})
	start = kwargs.get("start", 0)
	page_size = kwargs.get("page_size", 10)
	kwargs.get("minimize", False)
	total_count = 0

	items = []
	if record_type == RecordLicenseType.FACILITY.value:
		# Filter Facility Record by license status
		if filters and "license_status" in filters:
			facility_ids = frappe.get_list("License Records", fields=["facility_record_id"], filters=filters)

			# items = license_refs
			items = frappe.get_list(
				"Facility Record",
				fields=["name"],
				filters={
					"hie_facility_id": ("in", [i.get("facility_record_id", None) for i in facility_ids])
				},
				limit_start=start,
				limit_page_length=page_size,
			)

			total_count = len(items)

		# Filter Facility Record by license type
		elif filters and "license_type" in filters:
			facility_ids = frappe.get_list("License Records", fields=["facility_record_id"], filters=filters)

			items = frappe.get_list(
				"Facility Record",
				fields=["name"],
				filters={
					"hie_facility_id": ("in", [i.get("facility_record_id", None) for i in facility_ids])
				},
				limit_start=start,
				limit_page_length=page_size,
			)
			total_count = len(items)
		elif filters and "facility_id" in filters:
			facility_ids = frappe.get_list("License Records", fields=["facility_record_id"], filters=filters)

			items = frappe.get_list(
				"Facility Record",
				fields=["name"],
				filters={
					"hie_facility_id": ("in", [i.get("facility_record_id", None) for i in facility_ids])
				},
				limit_start=start,
				limit_page_length=page_size,
			)
			total_count = len(items)
		# Filter Facility Record by is_archived
		elif filters and "is_archived" in filters:
			facility_ids = frappe.get_list("License Records", fields=["facility_record_id"], filters=filters)

			items = frappe.get_list(
				"Facility Record",
				fields=["name"],
				filters={
					"hie_facility_id": ("in", [i.get("facility_record_id", None) for i in facility_ids])
				},
				limit_start=start,
				limit_page_length=page_size,
			)
			total_count = len(items)

		elif filters and "license_number" in filters:
			facility_ids = frappe.get_list("License Records", fields=["facility_record_id"], filters=filters)

			items = frappe.get_list(
				"Facility Record",
				fields=["name"],
				filters={
					"hie_facility_id": ("in", [i.get("facility_record_id", None) for i in facility_ids])
				},
				limit_start=start,
				limit_page_length=page_size,
			)
			total_count = len(items)

		else:
			total_count = frappe.db.count("Facility Record")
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
				"License Records", fields=["professional_record_id"], filters=filters
			)

			items = frappe.get_list(
				"Professional Record",
				fields=["name"],
				filters={"name": ("in", [i.get("professional_record_id", None) for i in professional_ids])},
				limit_start=start,
				limit_page_length=page_size,
			)
			total_count = len(items)
		# Filter Professional Record by license type
		elif filters and "license_type" in filters:
			professional_ids = frappe.get_list(
				"License Records", fields=["professional_record_id"], filters=filters
			)

			items = frappe.get_list(
				"Professional Record",
				fields=["name"],
				filters={"name": ("in", [i.get("professional_record_id", None) for i in professional_ids])},
				limit_start=start,
				limit_page_length=page_size,
			)
			total_count = len(items)
		# Filter Professional Record by license is_archived
		elif filters and "is_archived" in filters:
			professional_ids = frappe.get_list(
				"License Records", fields=["professional_record_id"], filters=filters
			)

			items = frappe.get_list(
				"Professional Record",
				fields=["name"],
				filters={"name": ("in", [i.get("professional_record_id", None) for i in professional_ids])},
				limit_start=start,
				limit_page_length=page_size,
			)
			total_count = len(items)
		elif filters and "license_number" in filters:
			professional_ids = frappe.get_list(
				"License Records", fields=["professional_record_id"], filters=filters
			)
			items = frappe.get_list(
				"Professional Record",
				fields=["name"],
				filters={"name": ("in", [i.get("professional_record_id", None) for i in professional_ids])},
				limit_start=start,
				limit_page_length=page_size,
			)
			total_count = len(items)
		elif filters and "identification_number" in filters:
			items = frappe.get_list(
				"Professional Record",
				fields=["name"],
				filters=filters,
				limit_start=start,
				limit_page_length=page_size,
			)
			total_count = len(items)
		else:
			total_count = frappe.db.count("Professional Record")
			items = frappe.get_list(
				"Professional Record",
				fields=["name"],
				filters=filters,
				limit_start=start,
				limit_page_length=page_size,
			)
	return (items, total_count)


def get_metrics_data(filters: dict[str, Any]) -> tuple[dict[str, int], dict[str, int]]:
	total_licenses = {"total": 0}
	approved_licenses = {"total": 0}
	denied_licenses = {"total": 0}
	expired_licenses = {"total": 0}
	in_review_licenses = {"total": 0}
	suspended_licenses = {"total": 0}

	total_licenses["total"] = get_count_rbaced("License Records", filters=filters)
	# Use DB-side counts per status instead of iterating all records
	base_filters = dict(filters) if filters else {}

	# total (override previous list-based total with a DB count for efficiency)
	total_licenses["total"] = get_count_rbaced("License Records", base_filters)

	approved_licenses["total"] = get_count_rbaced(
		"License Records", {**base_filters, "license_status": LicenseStatusEnum.APPROVED.value}
	)
	denied_licenses["total"] = get_count_rbaced(
		"License Records", {**base_filters, "license_status": LicenseStatusEnum.DENIED.value}
	)
	expired_licenses["total"] = get_count_rbaced(
		"License Records", {**base_filters, "license_status": LicenseStatusEnum.EXPIRED.value}
	)
	in_review_licenses["total"] = get_count_rbaced(
		"License Records", {**base_filters, "license_status": LicenseStatusEnum.IN_REVIEW.value}
	)
	suspended_licenses["total"] = get_count_rbaced(
		"License Records", {**base_filters, "license_status": LicenseStatusEnum.SUSPENDED.value}
	)
	# stats for total licenses
	total_licenses["trend_direction"], total_licenses["trend_value"] = get_trend_value("total", filters)

	# stats for approved licenses (use correct variable name)
	approved_licenses["trend_direction"], approved_licenses["trend_value"] = get_trend_value(
		LicenseStatusEnum.APPROVED.value, filters
	)
	# stats for denied licenses
	denied_licenses["trend_direction"], denied_licenses["trend_value"] = get_trend_value(
		LicenseStatusEnum.DENIED.value, filters
	)
	# stats for expired licenses
	expired_licenses["trend_direction"], expired_licenses["trend_value"] = get_trend_value(
		LicenseStatusEnum.EXPIRED.value, filters
	)
	# stats for in review licenses
	in_review_licenses["trend_direction"], in_review_licenses["trend_value"] = get_trend_value(
		LicenseStatusEnum.IN_REVIEW.value, filters
	)
	# stats for suspended licenses
	suspended_licenses["trend_direction"], suspended_licenses["trend_value"] = get_trend_value(
		LicenseStatusEnum.SUSPENDED.value, filters
	)

	return (
		total_licenses,
		approved_licenses,
		denied_licenses,
		expired_licenses,
		in_review_licenses,
		suspended_licenses,
	)


def get_trend_value(license_status: str, _filters: dict) -> tuple[float, str]:
	try:
		filters = dict(_filters) if _filters else {}

		if license_status != "total":
			filters["license_status"] = license_status

		today = datetime.now(timezone.utc)
		latest_end = today
		latest_start = latest_end - timedelta(days=29)  # inclusive 30-day window
		prev_end = latest_start - timedelta(days=1)
		prev_start = prev_end - timedelta(days=29)

		fmt = "%Y-%m-%d"
		latest_range = [latest_start.strftime(fmt), latest_end.strftime(fmt)]
		prev_range = [prev_start.strftime(fmt), prev_end.strftime(fmt)]

		latest_filters = dict(filters)
		latest_filters["creation"] = ("between", latest_range)
		latest_count = get_count_rbaced("License Records", filters=latest_filters)

		prev_filters = dict(filters)
		prev_filters["creation"] = ("between", prev_range)
		prev_count = get_count_rbaced("License Records", filters=prev_filters)

		return compute_trend(latest_count, prev_count)
	except Exception as e:
		# Log and return a safe default tuple to avoid unpacking None
		frappe.log_error("Dashboard license metrics error", str(e))
		try:
			frappe.local.response["http_status_code"] = 400
			# frappe.local.response["error"] = "Unexpected error occurred while calculating trend data. Please try again!"
			frappe.local.response["error"] = e
		except Exception:
			# ignore if response context not available
			pass
		return 0.0, "neutral"


def get_main_dashboard_metrics_data() -> tuple[dict, dict, dict, dict, dict, dict, dict, dict, dict]:
	# Use site-aware cache key
	try:
		site = f"{frappe.local.site}_{frappe.session.user}"
	except Exception:
		site = "default"

	cache_key = f"main_dashboard_metrics:{site}"
	cache_ttl = 300  # seconds (5 minutes)

	# Try to read from cache (frappe.cache wrapper backed by Redis)
	try:
		cached = frappe.cache().get_value(cache_key)
		if cached:
			# stored as JSON list of return items
			return tuple(json.loads(cached))
	except Exception:
		# proceed to compute if cache access fails
		pass

	# New Registrations
	facilities_licenses = {}
	professional_licenses = {}

	(new_registration_trend_direction, new_registration_trend_value) = get_main_dashboard_trend_value(
		"License Records", _filters={"license_status": LicenseStatusEnum.IN_REVIEW.value}
	)
	new_registrations = {
		"total": get_count_rbaced("License Records", {"license_status": LicenseStatusEnum.IN_REVIEW.value}),
		"trend_value": new_registration_trend_value,
		"trend_direction": new_registration_trend_direction,
	}
	# Licensed Applicants
	(license_applicant_trend_direction, license_applicant_trend_value) = get_main_dashboard_trend_value(
		"License Records", _filters={"license_status": LicenseStatusEnum.APPROVED.value}
	)
	licensed_applicants = {
		"total": get_count_rbaced("License Records", {"license_status": LicenseStatusEnum.APPROVED.value}),
		"trend_value": license_applicant_trend_value,
		"trend_direction": license_applicant_trend_direction,
	}
	# Unlicensed Applicants (optimized count using RBAC-safe execute + LEFT JOIN)
	try:
		# Join Professional Record to License Records but only match non-suspended professional licenses.
		# Professionals with no matching lr (lr.name IS NULL) are considered "unlicensed" (or only have suspended licenses).
		join_clause = (
			"LEFT JOIN `tabLicense Records` lr "
			"ON lr.professional_record_id = `tabProfessional Record`.name "
			f"AND lr.license_grouping = {frappe.db.escape(RecordLicenseType.PROFESSIONAL_CATEGORY.value)} "
			f"AND lr.license_status != {frappe.db.escape(LicenseStatusEnum.SUSPENDED.value)}"
		)

		data = get_count_rbaced(
			"Professional Record",
			filters={"name": None},
			fields=["count(`tabProfessional Record`.name) as total"],
			join=join_clause,
		)

		unlicensed_total = data[0]["total"] if data else 0
	except Exception:
		# Fallback to the original (safer) approach if the optimized query fails
		approved_professional_links = frappe.get_list(
			"License Records",
			filters={
				"license_status": ("!=", LicenseStatusEnum.SUSPENDED.value),
				"license_grouping": RecordLicenseType.PROFESSIONAL_CATEGORY.value,
			},
			fields=["professional_record_id"],
		)
		approved_professional_ids = [
			r.get("professional_record_id")
			for r in approved_professional_links
			if r.get("professional_record_id")
		]

		if approved_professional_ids:
			unlicensed_total = get_count_rbaced(
				"Professional Record", {"name": ("not in", approved_professional_ids)}
			)
		else:
			unlicensed_total = get_count_rbaced("Professional Record", {})
	(unlicense_applicant_trend_direction, unlicense_applicant_trend_value) = get_main_dashboard_trend_value(
		"Professional Record",
		_filters={"name": None},
		fields=["count(`tabProfessional Record`.name) as total"],
		join=join_clause,
	)
	# Unlicensed Applicants: Professionals without a "Health Professional" license or With a Suspended license
	approved_professional_links = frappe.get_list(
		"License Records",
		filters={
			"license_status": ("!=", LicenseStatusEnum.SUSPENDED.value),
			"license_grouping": RecordLicenseType.PROFESSIONAL_CATEGORY.value,
		},
		fields=["professional_record_id"],
	)
	approved_professional_ids = [
		r.get("professional_record_id")
		for r in approved_professional_links
		if r.get("professional_record_id")
	]

	if approved_professional_ids:
		unlicensed_total = get_count_rbaced(
			"Professional Record", {"name": ("not in", approved_professional_ids)}
		)
	else:
		# no approved professional licenses -> all professionals are unlicensed
		unlicensed_total = get_count_rbaced("Professional Record", {})

	unlicensed_applicants = {
		"total": unlicensed_total,
		"trend_value": unlicense_applicant_trend_value,
		"trend_direction": unlicense_applicant_trend_direction,
	}
	# Health Professionals
	(health_professionals_trend_direction, health_professionals_trend_value) = get_main_dashboard_trend_value(
		"Professional Record"
	)
	health_professionals = {
		"total": get_count_rbaced("Professional Record", {}),
		"trend_value": health_professionals_trend_value,
		"trend_direction": health_professionals_trend_direction,
	}

	# Health Facilities
	(health_facility_trend_direction, health_facility_trend_value) = get_main_dashboard_trend_value(
		"Facility Record"
	)
	health_facilities = {
		"total": get_count_rbaced("Facility Record", {}),
		"trend_value": health_facility_trend_value,
		"trend_direction": health_facility_trend_direction,
	}
	# clearer unpacking: capture the tuple first, then assign to explicit keys
	facilities_metrics = get_metrics_data({"license_grouping": RecordLicenseType.FACILITY_CATEGORY.value})
	(
		facilities_licenses["total_licenses"],
		facilities_licenses["approved_licenses"],
		facilities_licenses["denied_licenses"],
		facilities_licenses["expired_licenses"],
		facilities_licenses["in_review_licenses"],
		facilities_licenses["suspended_licenses"],
	) = facilities_metrics

	professional_metrics = get_metrics_data(
		{"license_grouping": RecordLicenseType.PROFESSIONAL_CATEGORY.value}
	)

	(
		professional_licenses["total_licenses"],
		professional_licenses["approved_licenses"],
		professional_licenses["denied_licenses"],
		professional_licenses["expired_licenses"],
		professional_licenses["in_review_licenses"],
		professional_licenses["suspended_licenses"],
	) = professional_metrics

	def _shift_month(dt: datetime, offset: int) -> datetime:
		# return the first day of the month offset months from dt (offset can be negative)
		month_index = dt.month - 1 + offset
		year = dt.year + month_index // 12
		month = month_index % 12 + 1
		return datetime(year, month, 1, tzinfo=timezone.utc)

	def get_compliance_trend_chart(
		filters: dict[str, Any] | None = None, months: int = 12
	) -> dict[str, dict[str, int]]:
		"""
		Calculate counts for the last `months` months (default 12) for:
		        - Facility Record creations per month
		        - Professional Record creations per month

		Returns a dict in the shape:
		{"data": {"Jan": {"facilities": N, "professionals": M}, ... }}
		"""
		base_filters = dict(filters) if filters else {}

		today = datetime.now(timezone.utc)
		months_data: dict[str, dict[str, int]] = {}
		for offset in range(-months + 1, 1):  # e.g. -11..0 for 12 months
			month_start = _shift_month(today, offset)
			next_month_start = _shift_month(today, offset + 1)
			month_start_str = month_start.strftime("%Y-%m-%d")
			month_end_str = (next_month_start - timedelta(days=1)).strftime("%Y-%m-%d")

			month_label = month_start.strftime("%b,%y")  # e.g. "Jan,24"

			facility_count = get_count_rbaced(
				"Compliance Issue",
				{
					**base_filters,
					"creation": ("between", [month_start_str, month_end_str]),
					"facility_record_id": ("!=", None),
				},
			)

			professional_count = get_count_rbaced(
				"Compliance Issue",
				{
					**base_filters,
					"creation": ("between", [month_start_str, month_end_str]),
					"facility_record_id": None,
				},
			)

			months_data[month_label] = {"facilities": facility_count, "professionals": professional_count}

		return {"data": months_data}

	compliance_trend_chart = get_compliance_trend_chart()
	# Count professionals with and without Professional Affiliation entries
	try:
		# Professionals with at least one affiliation (use DISTINCT to avoid double-counting)
		join_affiliated = (
			"INNER JOIN `tabProfessional Affiliation` pa ON pa.health_worker = `tabProfessional Record`.name"
		)
		affiliated_total = get_count_rbaced(
			"Professional Record",
			fields=["count(distinct `tabProfessional Record`.name) as total"],
			join=join_affiliated,
		)

		# Professionals without any affiliation (LEFT JOIN + name IS NULL)
		join_non_affiliated = (
			"LEFT JOIN `tabProfessional Affiliation` pa ON pa.health_worker = `tabProfessional Record`.name"
		)
		non_affiliated_total = get_count_rbaced(
			"Professional Record",
			filters={"name": None},
			fields=["count(`tabProfessional Record`.name) as total"],
			join=join_non_affiliated,
		)
	except Exception:
		# Fallback: compute from lists if optimized queries fail
		aff_links = frappe.get_list("Professional Affiliation", fields=["health_worker"])
		affiliated_ids = {r.get("health_worker") for r in aff_links if r.get("health_worker")}
		if affiliated_ids:
			affiliated_total = get_count_rbaced("Professional Record", {"name": ("in", list(affiliated_ids))})
			non_affiliated_total = get_count_rbaced(
				"Professional Record", {"name": ("not in", list(affiliated_ids))}
			)
		else:
			affiliated_total = 0
			non_affiliated_total = get_count_rbaced("Professional Record", {})

	health_workers = {
		"affiliated": affiliated_total,
		"non_affiliated": non_affiliated_total,
	}

	result = (
		new_registrations,
		health_professionals,
		licensed_applicants,
		unlicensed_applicants,
		health_facilities,
		health_workers,
		facilities_licenses,
		professional_licenses,
		compliance_trend_chart,
	)

	# Cache the serialized result for TTL seconds
	try:
		frappe.cache().set_value(cache_key, json.dumps(list(result)), expires=cache_ttl)
	except Exception:
		# ignore cache write failures
		pass

	return result


def get_main_dashboard_trend_value(
	doc_type: str, duration=30, _filters=None, fields=None, join=None
) -> tuple[float, str]:
	try:
		filters = dict(_filters) if _filters else {}

		today = datetime.now(timezone.utc)
		latest_end = today
		latest_start = latest_end - timedelta(days=duration - 1)  # inclusive 30-day window
		prev_end = latest_start - timedelta(days=1)
		prev_start = prev_end - timedelta(days=duration - 1)

		fmt = "%Y-%m-%d"
		latest_range = [latest_start.strftime(fmt), latest_end.strftime(fmt)]
		prev_range = [prev_start.strftime(fmt), prev_end.strftime(fmt)]

		latest_filters = dict(filters)
		latest_filters["creation"] = ("between", latest_range)
		latest_count = get_count_rbaced(doc_type, filters=latest_filters, fields=fields, join=join)

		prev_filters = dict(filters)
		prev_filters["creation"] = ("between", prev_range)
		prev_count = get_count_rbaced(doc_type, filters=prev_filters, fields=fields, join=join)
		return compute_trend(latest_count, prev_count)

	except Exception as e:
		# Log and return a safe default tuple to avoid unpacking None
		frappe.log_error("Main dashboard license metrics error", str(e))
		try:
			frappe.local.response["http_status_code"] = 500
			frappe.local.response["error"] = (
				"Unexpected error occurred while calculating metrics trend data. Please try again!"
			)
		except Exception:
			# ignore if response context not available
			pass
		return 0.0, "neutral"


def get_count_rbaced(doctype: str, filters=None, fields=None, join=None) -> int:
	"""
	        ✅ This method uses the Desk frappe.desk.reportview.execute
	- Uses SQL COUNT(name)
	- Does not load rows like frappe.get_list
	- Applies full RBAC
	- Scales to millions of records
	"""
	if fields is None:
		fields = ["count(name) as total"]
	filters = filters or {}
	try:
		data = execute(
			doctype,
			fields=fields,
			filters=filters,
			join=join,
			user=frappe.session.user,
			ignore_permissions=False,
		)
		return data[0]["total"] if data else 0
	except Exception as e:
		# Log the error server-side but do not expose detailed error messages to the client
		frappe.log_error(f"RBAC count error: {e!s}", "get_count_rbaced")
		# Return a safe default silently to avoid leaking permission details in responses
		return 0
