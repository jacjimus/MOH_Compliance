import frappe
from consent_management.consent_management.api.auth import auth_required

from compliance_360.api.settings.config import fetch_notification_channels, fetch_professional_license_actions
from compliance_360.schemas.format_response import api_response_formatter
from compliance_360.schemas.license_record import LicenseActionEnum, LicenseRecord, LicenseStatusEnum
from compliance_360.schemas.professional_license import ProfessionalLicense, ProfessionalLicenseDetail
from compliance_360.utils.apply_encryption import PIIEncryptionDecryption
from compliance_360.utils.common import get_license_action_dict, parse_param
from compliance_360.utils.licenses import RecordLicenseType, get_data, get_data_response


@frappe.whitelist()
@auth_required()
def get_professional_licenses(**kwargs):
	if isinstance(kwargs, str):
		kwargs = frappe.parse_json(kwargs)

	page = parse_param(kwargs.get("page"), 1)
	page_size = parse_param(kwargs.get("page_size"), 5)
	license_number = parse_param(kwargs.get("license_number"))
	identification_number = parse_param(kwargs.get("identification_number"))
	license_status = parse_param(kwargs.get("license_status"), preserve_case=False)
	is_archived = parse_param(kwargs.get("is_archived"), False)
	payment_status = parse_param(kwargs.get("payment_status"), False)
	registration_number = parse_param(kwargs.get("registration_number"))
	debug_mode = parse_param(kwargs.get("debug_mode"), False)
	minimize = parse_param(kwargs.get("minimize"), False)

	start = (page - 1) * page_size
	end = start + page_size
	filters = {}
	licenses = []
	response = []
	total_count = 0

	agent = frappe.request.headers.get("X-HIE-AGENT")

	if not agent:
		frappe.local.response["http_status_code"] = 400
		frappe.local.response["error"] = "Missing X-HIE-AGENT header"
		return

	if license_number:
		filters["name"] = license_number
	if identification_number:
		filters["identification_number"] = identification_number
	if payment_status:
		filters["payment_status"] = payment_status
	if license_status:
		filters["license_status"] = license_status
	if is_archived:
		filters["is_archived"] = is_archived
	if registration_number:
		filters["professional_record_id"] = registration_number
	else:
		filters["professional_record_id"] = ["is", "set"]

	try:
		total_count = frappe.db.count(
			"License Records",
			filters={"license_grouping": "Health Professional", "professional_record_id": ["is", "set"]},
		)

		licenses = frappe.get_list(
			"License Records",
			fields=[
				"name",
				"license_reference",
				"professional_record_id",
				"license_start_date",
				"license_end_date",
				"license_type",
				"license_status",
				"payment_status",
				"is_archived",
			],
			filters={**filters, "license_grouping": "Health Professional"},
			limit_start=start,
			limit_page_length=end,
		)

		for license in licenses:
			profession = license.get("professional_record_id", None)
			if frappe.db.exists("Professional Record", profession):
				professional = frappe.get_doc("Professional Record", profession)

			if minimize:
				response.append(
					ProfessionalLicense(
						license_number=license.get("name", None),
						registration_number=professional.get("registration_number", None)
						if professional
						else None,
						passport_number=professional.get("passport_number", None) if professional else None,
						license_type=license.get("license_type", None),
						date_of_issuance=license.get("license_start_date", None),
						date_of_expiry=license.get("license_end_date", None),
						payment_status=license.get("payment_status", None),
						license_status=license.get("license_status", None),
						is_archived=bool(license.get("is_archived", False)),
					)
				)
			else:
				response.append(
					ProfessionalLicenseDetail(
						license_number=license.get("name", None),
						name=professional.get("full_name", None) if professional else None,
						address=professional.get("postal_address", None) if professional else None,
						email=professional.get("email_address", None) if professional else None,
						phone=professional.get("phone_number", None) if professional else None,
						country=professional.get("country", None) if professional else None,
						county=professional.get("county", None) if professional else None,
						category=professional.get("type_of_practice", None) if professional else None,
						degree=professional.get("degree", None) if professional else None,
						place_of_practice=professional.get("place_of_practice", None)
						if professional
						else None,
						registration_number=professional.get("registration_number", None)
						if professional
						else None,
						passport_number=professional.get("passport_number", None) if professional else None,
						identification_type=professional.get("identification_type", None)
						if professional
						else None,
						identification_number=professional.get("identification_number", None)
						if professional
						else None,
						date_of_issuance=license.get("license_start_date", None),
						date_of_expiry=license.get("license_end_date", None),
						license_type=license.get("license_type", None),
						payment_status=license.get("payment_status", None),
						license_status=license.get("license_status", None),
						reporting_channel=license.get("reporting_channel", None),
						is_archived=bool(license.get("is_archived", False)),
					)
				)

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
		try:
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
		except Exception as e:
			frappe.local.response["http_status_code"] = 500
			frappe.local.response["error"] = f"Unexpected error occurred. Please try again!. {e!s}"
			return

	except frappe.ValidationError as ve:
		frappe.log_error("Validation errors", str(ve))
		frappe.local.response["http_status_code"] = 417
		frappe.local.response["error"] = "Failed to Fetch Professional License."
		return
	except Exception as e:
		frappe.log_error("Unexpected errors", str(e))
		frappe.local.response["http_status_code"] = 500
		frappe.local.response["error"] = "Unexpected error occurred. Please try again!"
		return


@frappe.whitelist()
@auth_required()
def update_professional_license(**kwargs):
	kwargs.pop("cmd", None)

	if isinstance(kwargs, str):
		kwargs = frappe.parse_json(kwargs)

	license_number = kwargs.get("license_number", None)

	license_action_id = parse_param(kwargs.get("action"), preserve_case=True)
	notification_channel_id = parse_param(kwargs.get("channel", None), preserve_case=True)
	agent = frappe.request.headers.get("X-HIE-AGENT")
	debug_mode = int(kwargs.get("debug_mode", 0))
	license_actions = get_license_action_dict(
		license_actions=fetch_professional_license_actions(debug_mode=1, return_to_function=1)
	)

	if not license_number:
		frappe.local.response["http_status_code"] = 400
		frappe.local.response["error"] = "License Number is required"
		return

	# if not notification_channel_id:
	# 	frappe.local.response["http_status_code"] = 400
	# 	frappe.local.response["error"] = "Notification Channel is required"
	# 	return

	if not license_action_id:
		frappe.local.response["http_status_code"] = 400
		frappe.local.response["error"] = "License Action is required"
		return

	# license_actions
	try:
		if not frappe.db.exists("License Records", license_number):
			frappe.local.response["error"] = "License does not exist."
			frappe.local.response["http_status_code"] = 400
			return

		license_action = license_actions.get(license_action_id, None)
		frappe.get_doc("License Records", license_number).get("license_status", None)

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
			license.license_status = LicenseStatusEnum.IN_REVIEW.value

		if license_action == LicenseActionEnum.RENEWAL_REVIEW.value:
			license.license_actioned = license_action
			license.license_status = LicenseStatusEnum.RENEWAL_REVIEWED.value

		if license_action == LicenseActionEnum.APPROVE.value:
			license.license_actioned = license_action
			license.license_status = LicenseStatusEnum.APPROVED.value

		if license_action == LicenseActionEnum.REQUEST_INFO.value:
			license.license_actioned = license_action
			license.license_status = LicenseStatusEnum.INFO_REQUESTED.value

		notification_channels = fetch_notification_channels(return_to_function=True)

		current_channel = license.get("reporting_channel", None)

		notification_channel = None

		if not notification_channel_id:
			notification_channel = current_channel
		else:
			for channel in notification_channels:
				if channel.get("id", None) == notification_channel_id:
					notification_channel = channel.get("channel", None)

		license.reporting_channel = notification_channel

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
			license_type=license.get("license_type", None),
			reporting_channel=license.get("reporting_channel", None),
			professional_record_id=license.get("professional_record_id", None),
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
