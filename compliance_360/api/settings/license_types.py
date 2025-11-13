import frappe

from compliance_360.schemas.format_response import api_response_formatter
from compliance_360.schemas.license_types import ProfessionalLicenseType
from compliance_360.utils.apply_encryption import PIIEncryptionDecryption
from compliance_360.utils.common import parse_param


@frappe.whitelist()
def create_professional_license_type(**kwargs):
	"""
	Create a new professional license type.
	"""

	if not kwargs:
		frappe.local.response["http_status_code"] = 401
		frappe.local.response["error"] = "Missing mandatory request parameters"
		return

	if isinstance(kwargs, str):
		kwargs = frappe.parse_json(kwargs)

	# Request params
	debug_mode = parse_param(kwargs.get("debug_mode"), False)

	license_name = parse_param(kwargs.get("license_name"), preserve_case=True)

	if not license_name:
		frappe.local.response["http_status_code"] = 401
		frappe.local.response["error"] = "Missing required request parameters"
		return
	description = parse_param(kwargs.get("description"), preserve_case=True)

	if not description:
		frappe.local.response["http_status_code"] = 401
		frappe.local.response["error"] = "Missing required request parameters"
		return

	cadre = parse_param(kwargs.get("cadre"), preserve_case=True)
	qualification = parse_param(kwargs.get("qualification"), preserve_case=True)
	minimum_points_required = parse_param(kwargs.get("minimum_points_required"), preserve_case=True)
	duration = parse_param(kwargs.get("duration"), preserve_case=False)
	duration_type = parse_param(kwargs.get("duration_type"), preserve_case=False)
	license_fees = parse_param(kwargs.get("license_fees"), preserve_case=True)
	renewable = parse_param(kwargs.get("renewable"), 0, preserve_case=True)

	agent = frappe.request.headers.get("X-HIE-AGENT")

	if not agent:
		frappe.local.response["http_status_code"] = 401
		frappe.local.response["error"] = "Agent Missing in Request Headers"
		return

	try:
		# Check if license type exists
		if frappe.db.exists("Professional License Type", {"license_name": license_name}):
			frappe.local.response["http_status_code"] = 409
			frappe.local.response["error"] = f"Professional license type '{license_name}' already exists"
			return

		# Create a new license type
		config_doc = frappe.new_doc("Regulator Configuration Settings")
		config_doc.append(
			"professional_license_type",
			ProfessionalLicenseType(
				license_name=license_name,
				description=description,
				cadre=cadre,
				qualification=qualification,
				minimum_points_required=minimum_points_required,
				duration=duration.title() if duration else None,
				duration_type=duration_type.title() if duration_type else None,
				license_fees=license_fees,
				renewable=renewable,
			),
		)

		config_doc.insert()

		if debug_mode:
			try:
				response = PIIEncryptionDecryption(
					payload=f"Created professional license type: {config_doc.professional_license_type[0].get('license_name', None)}",
					agent=agent,
				).encrypt_payload()
				return api_response_formatter(
					success=True,
					data=response,
					status_code=201,
				)
			except Exception as e:
				frappe.local.response["http_status_code"] = 500
				frappe.local.response["error"] = f"Unexpected error occurred. Please try again!. {e!s}"
				return
		else:
			return api_response_formatter(
				success=True,
				data=f"Created professional license type: {config_doc.professional_license_type[0].get('license_name', None)}",
				status_code=201,
			)
	except frappe.ValidationError:
		frappe.local.response["http_status_code"] = 409
		frappe.local.response["error"] = "Unexpected error occurred. Please try again!."
		return
	except Exception as e:
		frappe.local.response["http_status_code"] = 500
		frappe.local.response["error"] = f"Unable to create license type: {e!s}"
		return
