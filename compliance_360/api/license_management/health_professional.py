import frappe
from consent_management.consent_management.api.auth import auth_required
from frappe import auth

from compliance_360.schemas.format_response import api_response_formatter
from compliance_360.schemas.health_professional import HealthProfessional, HealthProfessionalDetail
from compliance_360.schemas.license_record import LicenseRecord
from compliance_360.utils.apply_encryption import PIIEncryptionDecryption
from compliance_360.utils.common import extract_license_record_fields, parse_param
from compliance_360.utils.licenses import RecordLicenseType, get_data, get_data_response


@frappe.whitelist()
@auth_required()
def get_health_professionals(**kwargs):
	"""
	Fetch health professional licenses
	"""
	payload = kwargs

	if isinstance(payload, str):
		payload = frappe.parse_json(payload)

	license_number = parse_param(payload.get("license_number"), preserve_case=False)
	identification_number = parse_param(payload.get("identification_number"), preserve_case=False)
	registration_number = parse_param(payload.get("registration_number"), preserve_case=False)
	identification_type = parse_param(payload.get("identification_type"), preserve_case=False)
	first_name = parse_param(payload.get("first_name"), preserve_case=False)
	middle_name = parse_param(payload.get("middle_name"), preserve_case=False)
	last_name = parse_param(payload.get("last_name"), preserve_case=False)
	debug_mode = parse_param(payload.get("debug_mode"), False)
	license_status = parse_param(payload.get("license_status"))
	is_archived = parse_param(payload.get("is_archived"), False)
	minimize = parse_param(payload.get("minimize"), False)
	page = parse_param(payload.get("page"), 1)
	page_size = parse_param(payload.get("page_size"), 5)

	start = (page - 1) * page_size
	end = start + page_size

	agent = frappe.request.headers.get("X-HIE-AGENT")

	if not agent:
		frappe.response["http_status_code"] = 401
		frappe.response["error"] = "Missing X-HIE-AGENT header"
		return

	health_professional_filters = {}

	if license_number:
		health_professional_filters["license_reference"] = license_number
	if identification_number:
		health_professional_filters["identification_number"] = identification_number
	if registration_number:
		health_professional_filters["registration_number"] = registration_number
	if first_name:
		health_professional_filters["first_name"] = first_name
	if middle_name:
		health_professional_filters["middle_name"] = middle_name
	if identification_type:
		health_professional_filters["identification_type"] = identification_type
	if last_name:
		health_professional_filters["last_name"] = last_name
	if license_status:
		health_professional_filters["license_status"] = license_status
	if is_archived:
		health_professional_filters["is_archived"] = is_archived

	response = []
	try:
		professionals, total = get_data(
			filters=health_professional_filters,
			page_size=page_size,
			start=start,
			record_type=RecordLicenseType.PROFESSIONAL.value,
		)
		if health_professional_filters:
			total = len(professionals)
		response, total_count = get_data_response(
			filters=health_professional_filters,
			items=professionals,
			record_type=RecordLicenseType.PROFESSIONAL.value,
			minimize=minimize,
			total_count=total,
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
		frappe.local.response["error"] = "Failed to Fetch Health Professional License."
		return
	except Exception as e:
		frappe.log_error("Unexpected errors", str(e))
		frappe.local.response["http_status_code"] = 500
		frappe.local.response["error"] = str(e)
		return


@frappe.whitelist()
@auth_required()
def update_health_professional(**kwargs):
	if isinstance(kwargs, str):
		kwargs = frappe.parse_json(kwargs)

	full_name = parse_param(kwargs.get("full_name"))
	first_name = full_name.split(" ")[0].strip() if full_name else parse_param(kwargs.get("first_name"))
	last_name = full_name.split(" ")[1].strip() if full_name else parse_param(kwargs.get("last_name"))
	email = parse_param(kwargs.get("email"))
	phone = parse_param(kwargs.get("phone"))
	address = parse_param(kwargs.get("address"))
	country = parse_param(kwargs.get("country"))
	nationality = parse_param(kwargs.get("nationality"))
	county = parse_param(kwargs.get("county"))
	registration_number = parse_param(kwargs.get("registration_number"), preserve_case=False)
	# category_of_practice = parse_param(kwargs.get("category_of_practice"))
	institute_of_graduation = parse_param(kwargs.get("institute_of_graduation"))
	degree = parse_param(kwargs.get("degree"))
	place_of_practice = parse_param(kwargs.get("place_of_practice"))
	license = parse_param(kwargs.get("license"))
	debug_mode = parse_param(kwargs.get("debug_mode"), False)

	if not registration_number:
		frappe.local.response["http_status_code"] = 400
		frappe.local.response["error"] = "Registration Number is required"
		return

	agent = frappe.request.headers.get("X-HIE-AGENT")

	if not agent:
		frappe.local.response["http_status_code"] = 401
		frappe.local.response["error"] = "Failed to authorize the request."
		return

	try:
		if not frappe.db.exists(
			{"doctype": "Professional Record", "registration_number": registration_number}
		):
			frappe.local.response["error"] = "Health Professional does not exist."
			frappe.local.response["http_status_code"] = 400
			return

		professional_record = frappe.get_doc("Professional Record", registration_number)
		professional_record.first_name = first_name if first_name else professional_record.first_name
		professional_record.last_name = last_name if last_name else professional_record.last_name
		professional_record.email_address = email if email else professional_record.email_address
		professional_record.phone_number = phone if phone else professional_record.phone_number
		professional_record.postal_address = address if address else professional_record.postal_address
		professional_record.country = country if country else professional_record.country
		professional_record.nationality = nationality if nationality else professional_record.nationality
		professional_record.county = county if county else professional_record.county
		# professional_record.category_of_practice = category_of_practice if category_of_practice else professional_record.category_of_practice
		professional_record.institute_of_graduation = (
			institute_of_graduation
			if institute_of_graduation
			else professional_record.institute_of_graduation
		)
		professional_record.degree = degree if degree else professional_record.degree
		professional_record.place_of_practice = (
			place_of_practice if place_of_practice else professional_record.place_of_practice
		)
		professional_record.save()

		# return license.get("license_id", None)
		if license:
			if not frappe.db.exists({"doctype": "License Record", "name": license.get("license_id", None)}):
				frappe.local.response["error"] = "License does not exist."
				frappe.local.response["http_status_code"] = 400
				return
			license_record = frappe.get_doc("License Record", license.get("license_id", None))
			license_record.license_type = (
				license.license_type if license.license_type else license_record.license_type
			)
			license_record.license_fee = (
				license.license_fee if license.license_fee else license_record.license_fee
			)
			license_record.expiry_date = (
				license.expiry_date if license.expiry_date else license_record.expiry_date
			)
			license_record.date_of_issuance = (
				license.date_of_issuance if license.date_of_issuance else license_record.date_of_issuance
			)
			license.save()

		frappe.db.commit()

		response = dict(
			professional_record=professional_record,
		)

		if debug_mode:
			return api_response_formatter(success=True, data=response, status_code=200)

		response = PIIEncryptionDecryption(payload=response, agent=agent).encrypt_payload()
		return api_response_formatter(success=True, data=response, status_code=200)

	except Exception as e:
		frappe.log_error("Failed to health professional", str(e))
		frappe.local.response["http_status_code"] = 500
		frappe.local.response["error"] = "Unexpected error occurred. Please try again."
		return
