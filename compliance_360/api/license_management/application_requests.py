import json

import frappe
from consent_management.consent_management.api.auth import auth_required
from frappe import _

from compliance_360.schemas.format_response import api_response_formatter
from compliance_360.utils.apply_encryption import PIIEncryptionDecryption
from compliance_360.utils.common import parse_param


@frappe.whitelist()
@auth_required()
def create_application_request(**kwargs):
	"""
	Create a new license application request from external systems (F360, P360).
	Accepts facility details, additional details, attachments, and comments.
	"""
	payload = kwargs

	if isinstance(payload, str):
		payload = json.loads(payload)

	try:
		# Extract main sections from payload
		facility_details = payload.get("facility_details", {})
		additional_details = payload.get("additional_details", {})
		attachments = payload.get("attachments", {})
		comment = payload.get("comment")

		# Validate required fields
		registration_number = facility_details.get("registration_number")
		if not registration_number:
			frappe.local.response["http_status_code"] = 400
			return api_response_formatter(
				status_code=400,
				message="Validation failed.",
				data={"errors": {"facility_details.registration_number": ["This field is required"]}},
			)

		# Validate attachment file formats (must be PDFs)
		certificate_document = attachments.get("certificate_document")
		payment_receipt = attachments.get("payment_receipt")

		if certificate_document and not certificate_document.lower().endswith(".pdf"):
			frappe.local.response["http_status_code"] = 415
			return api_response_formatter(
				status_code=415,
				message="Invalid document format. Only PDF is allowed.",
				data=None,
			)

		if payment_receipt and not payment_receipt.lower().endswith(".pdf"):
			frappe.local.response["http_status_code"] = 415
			return api_response_formatter(
				status_code=415,
				message="Invalid document format. Only PDF is allowed.",
				data=None,
			)

		# Create or update Facility Record
		facility_doc = None
		if frappe.db.exists("Facility Record", registration_number):
			facility_doc = frappe.get_doc("Facility Record", registration_number)
		else:
			return api_response_formatter(
				status_code=404,
				message="Facility not authorized to make license aplications",
				data=None,
			)

		# Map facility_details to Facility Record fields
		facility_doc.facility_name = facility_details.get("facility_name")
		facility_doc.facility_fid = facility_details.get("facility_fid")
		facility_doc.facility_code = facility_details.get("facility_code")
		facility_doc.registration_number = registration_number
		facility_doc.facility_owner = facility_details.get("facility_owner")
		facility_doc.facility_owner_type = facility_details.get("facility_owner_type")
		facility_doc.owner_board_registration_number = facility_details.get("owner_board_registration_number")
		facility_doc.owner_current_license_number = facility_details.get("owner_current_license_number")
		facility_doc.facility_type = facility_details.get("facility_type")
		facility_doc.facility_category = facility_details.get("facility_category")
		facility_doc.facility_level = facility_details.get("facility_level")
		facility_doc.operational_status = facility_details.get("operational_status")
		facility_doc.approved = facility_details.get("approved")

		# Map additional_details to Facility Record fields
		facility_doc.county = additional_details.get("county")
		facility_doc.sub_county = additional_details.get("sub_county")
		facility_doc.ward = additional_details.get("ward")
		facility_doc.constituency = additional_details.get("constituency")
		facility_doc.phone_number = additional_details.get("phone_number")
		facility_doc.email_address = additional_details.get("email_address")
		facility_doc.physical_address = additional_details.get("physical_address")
		facility_doc.industry = additional_details.get("industry")
		facility_doc.maximum_bed_allocation = additional_details.get("maximum_bed_allocation")
		facility_doc.number_of_beds = additional_details.get("number_of_beds")
		facility_doc.open_whole_day = additional_details.get("open_whole_day")
		facility_doc.open_public_holiday = additional_details.get("open_public_holiday")
		facility_doc.open_weekends = additional_details.get("open_weekends")
		facility_doc.open_late_night = additional_details.get("open_late_night")

		# Save or update the facility record
		if facility_doc.is_new():
			facility_doc.insert()
		else:
			facility_doc.save()

		# Create Application Request document
		app_doc = frappe.get_doc(
			{
				"doctype": "Application Requests",
				"registration_number": registration_number,
				"facility_name": facility_details.get("facility_name"),
				"application_data": json.dumps(payload),
				"status": "In-Review",
				"comment": comment,
				"certificate_document": certificate_document,
				"payment_receipt": payment_receipt,
			}
		)

		app_doc.insert()
		frappe.db.commit()

		frappe.local.response["http_status_code"] = 201
		return api_response_formatter(
			status_code=201,
			message="license application received successfully.",
			data={"application_id": app_doc.name},
		)

	except frappe.ValidationError as ve:
		frappe.log_error(frappe.get_traceback(), _("Create Application Request Validation Error"))
		frappe.local.response["http_status_code"] = 400
		return api_response_formatter(
			status_code=400,
			message="Validation failed.",
			data={"errors": str(ve)},
		)

	except Exception:
		frappe.log_error(frappe.get_traceback(), _("Create Application Request Error"))
		frappe.local.response["http_status_code"] = 500
		return api_response_formatter(
			status_code=500, message="Failed to create application request", data=None
		)
