import frappe
from typing import Any, List
from compliance_360.utils.common import parse_param
from compliance_360.schemas.format_response import api_response_formatter

from compliance_360.schemas.facility_license import (
	FacilityLicense,
	FacilityLicenseDetail,
)
from compliance_360.schemas.license_record import LicenseRecord, LicenseActionEnum, LicenseStatusEnum

from compliance_360.utils.apply_encryption import PIIEncryptionDecryption
from compliance_360.utils.common import extract_license_record_fields, get_license_action_dict
from compliance_360.api.settings.config import fetch_facility_license_actions
from compliance_360.utils.licenses import get_data_response, get_data, RecordLicenseType



@frappe.whitelist()
def get_health_facilities(**kwargs):
	"""
	Fetch health facility licenses
	"""
	payload = kwargs

	if isinstance(payload, str):
		payload = frappe.parse_json(payload)

	hie_facility_id = parse_param(payload.get("facility_id"))
	facility_name = parse_param(payload.get("facility_name"))
	license_id = parse_param(payload.get("id"))
	license_status = parse_param(payload.get("status"))
	minimize = parse_param(payload.get("minimize"), False)
	is_archived = parse_param(payload.get("is_archived"), False)


	debug_mode = parse_param(payload.get("debug_mode"), False)
	page = parse_param(payload.get("page"), 1)
	page_size = parse_param(payload.get("page_size"), 5)

	start = (page - 1) * page_size
	end = start + page_size

	agent = frappe.request.headers.get("X-HIE-AGENT")

	if not agent:
		frappe.local.response["http_status_code"] = 401
		frappe.local.response["error"] = "Failed to authorize the request."
		return

	health_facility_filters = {}

	if hie_facility_id:
		health_facility_filters["hie_facility_id"] = hie_facility_id
	if facility_name:
		health_facility_filters["facility_name"] = facility_name
	if license_id:
		health_facility_filters["name"] = license_id
	if license_status:
		health_facility_filters["license_status"] = license_status
	if is_archived:
		health_facility_filters["is_archived"] = is_archived

	response = []

	try:
		facilities = get_data(filters=health_facility_filters, page_size=page_size, start=start, record_type=RecordLicenseType.FACILITY.value)
		response, total_count = get_data_response(items=facilities, record_type=RecordLicenseType.FACILITY.value, minimize=minimize)

		if debug_mode:
			return api_response_formatter(
				success=True,
				data=response,
				status_code=200,
				pagination=dict(
					current_page=page,
					page_size=page_size,
					start=start,
					end=min(end, total_count),
					count=total_count,
				),
			)

		response = PIIEncryptionDecryption(payload=response, agent=agent).encrypt_payload()
		return api_response_formatter(
			success=True,
			data=response,
			status_code=200,
			pagination=dict(
				current_page=page,
				page_size=page_size,
				start=start,
				end=min(end, total_count),
				count=total_count,
			),
		)

	except frappe.ValidationError as ve:
		frappe.log_error("Validation errors", str(ve))
		frappe.local.response["http_status_code"] = 417
		frappe.local.response["error"] = "Failed to Fetch Health Facility License."
		return
	except Exception as e:
		frappe.log_error("Unexpected errors", str(e))
		frappe.local.response["http_status_code"] = 500
		frappe.local.response["error"] = "Unexpected error occurred. Please try again!"
		return


	except frappe.ValidationError as ve:
		frappe.log_error("Validation errors", str(ve))
		frappe.local.response["http_status_code"] = 417
		frappe.local.response["error"] = "Failed to Fetch Health Facility License."
		return
	except Exception as e:
		frappe.log_error("Unexpected errors", str(e))
		frappe.local.response["http_status_code"] = 500
		frappe.local.response["error"] = "Unexpected error occurred. Please try again!"
		return



@frappe.whitelist()
def update_facility_license(**kwargs):
	kwargs.pop("cmd", None)

	if isinstance(kwargs, str):
		kwargs = frappe.parse_json(kwargs)

	license_number = kwargs.get("license_number", None)

	license_action_id = parse_param(kwargs.get("action"), preserve_case=True)
	agent = frappe.request.headers.get("X-HIE-AGENT")
	debug_mode = int(kwargs.get("debug_mode", 0))
	license_actions = get_license_action_dict(license_actions=fetch_facility_license_actions(debug_mode=1, return_to_function=1))


	if not license_number:
		frappe.local.response["http_status_code"] = 400
		frappe.local.response["error"] = "License Number is required"
		return

	if not license_action_id:
		frappe.local.response["http_status_code"] = 400
		frappe.local.response["error"] = "License Action is required"
		return


	if license_action_id not in license_actions.keys():
		frappe.local.response["http_status_code"] = 400
		frappe.local.response["error"] = "Invalid license_number"
		return

	try:
		if not frappe.db.exists("License Records", license_number):
			frappe.local.response["error"] = "License does not exist."
			frappe.local.response["http_status_code"] = 400
			return

		license_action = license_actions.get(license_action_id, None)
		license_status = frappe.get_doc("License Records", license_number).get("license_status", None)


		license = frappe.get_doc("License Records", license_number)

		if license_action == LicenseActionEnum.SET_EXPIRED.value:
				license.license_actioned = license_action
				license.license_status = LicenseStatusEnum.EXPIRED.value

		if license_action == LicenseActionEnum.SUSPEND.value:
				license.license_actioned = license_action
				license.license_status = LicenseStatusEnum.SUSPENDED.value

		if license_action == LicenseActionEnum.DENY.value:
				license.license_actioned = license_action
				license.license_status = LicenseStatusEnum.DENIED.value

		if license_action == LicenseActionEnum.REVIEW.value:
				license.license_actioned = license_action
				license.license_status = LicenseStatusEnum.REVIEWED.value

		if license_action == LicenseActionEnum.RENEWAL_REVIEW.value:
				license.license_actioned = license_action
				license.license_status = LicenseStatusEnum.RENEWAL_REVIEWED.value

		if license_action == LicenseActionEnum.APPROVE.value:
				license.license_actioned = license_action
				license.license_status = LicenseStatusEnum.APPROVED.value

		if license_action == LicenseActionEnum.REQUEST_INFO.value:
				license.license_actioned = license_action
				license.license_status = LicenseStatusEnum.INFO_REQUESTED.value

		license.save()

		response = LicenseRecord(
			license_number=license.get("name", None),
			license_reference=license.get("license_reference", None),
			license_status=license.get("license_status", None),
			payment_status=license.get("payment_status", None),
			license_grouping=license.get("license_grouping", None),
			licensing_body=license.get("licensing_body", None),
			license_start_date=license.get("license_start_date", None),
			license_end_date=license.get("license_end_date", None),
			is_active=license.get("is_active", None),
			is_archived=license.get("is_archived", None),
			license_fee=license.get("license_fee", None),
			license_actioned=license.get("license_actioned", None),
			comments=license.get("comments", None),
			category_of_practice=license.get("category_of_practice", None),
			professional_record_id=license.get("professional_record_id", None),
			license_type=license.get("license_type", None),
			facility_record_id=license.get("facility_record_id", None)
		)

		if debug_mode:
			return api_response_formatter(success=True, data=response, status_code=200)

		response = PIIEncryptionDecryption(payload=response, agent=agent).encrypt_payload()
		return api_response_formatter(success=True, data=response, status_code=200)

	except Exception as e:
		frappe.log_error("Failed to update issue", str(e))
		frappe.local.response["http_status_code"] = 500
		frappe.local.response["error"] = "Unexpected error occurred. Please try again."
		return



@frappe.whitelist()
def get_health_facility_licenses(**kwargs):

	"""
	Fetch health facility licenses
	"""
	payload = kwargs

	if isinstance(payload, str):
		payload = frappe.parse_json(payload)

	hie_facility_id = parse_param(payload.get("facility_id"))
	facility_name = parse_param(payload.get("facility_name"))
	license_id = parse_param(payload.get("id"))
	license_status = parse_param(payload.get("status"))
	registration_number = parse_param(payload.get("registration_number"))
	minimize = parse_param(payload.get("minimize"), False)
	is_archived = parse_param(payload.get("is_archived"), False)


	debug_mode = parse_param(payload.get("debug_mode"), False)
	page = parse_param(payload.get("page"), 1)
	page_size = parse_param(payload.get("page_size"), 5)

	start = (page - 1) * page_size
	end = start + page_size

	response = []

	agent = frappe.request.headers.get("X-HIE-AGENT")

	if not agent:
		frappe.local.response["http_status_code"] = 401
		frappe.local.response["error"] = "Failed to authorize the request."
		return

	health_facility_filters = {}

	if hie_facility_id:
		health_facility_filters["hie_facility_id"] = hie_facility_id
	if registration_number:
		health_facility_filters["registration_number"] = hie_facility_id
	if facility_name:
		health_facility_filters["facility_name"] = facility_name
	if license_id:
		health_facility_filters["name"] = license_id
	if license_status:
		health_facility_filters["license_status"] = license_status
	if is_archived:
		health_facility_filters["is_archived"] = is_archived


	licenses = frappe.get_list(
		'License Records',
		fields=["name", "license_reference", "facility_record_id", "license_type", "license_status", "payment_status", "is_archived"],
		filters={
		**health_facility_filters,
		"facility_record_id": ["is", "set"],
		"license_grouping": "Health Facility"
		},
		limit_start=start,
		limit_page_length=end
	)

	for license in licenses:
		facility_record_id = license.get("facility_record_id", None)
		facility = frappe.get_doc('Facility Record', facility_record_id)

		return facility
		response.append(
			FacilityLicense(
				facility_name=facility.get("facility_name", None),
				facility_id=facility.get("facility_record_id", None) if facility else None,
				license_number=license.get("name", None),
				category=facility.get("facility-category", None) if facility else None,
				owner=facility.get("owner", None) if facility else None,
				facility_type=facility.get("facility_type", None) if facility else None,
				payment_status=license.get("payment_status", None),
				status=license.get("license_status", None),
				is_archived=bool(license.get("is_archived", False))
				)
		)

	if facility_record_id:
		health_facility_filters["registration_number"] = facility_record_id


	if "registration_number" in health_facility_filters:
		response = [license for license in response if license.get("registration_number", None) == health_facility_filters["registration_number"]]


	total_count = len(response)

	return api_response_formatter(
			success=True,
			data=response,
			status_code=200,
			pagination=dict(
				current_page=page,
				page_size=page_size,
				start=0,
				end=min(end, total_count),
				count=total_count,
			),
	)
