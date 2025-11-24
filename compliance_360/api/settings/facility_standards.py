import frappe
from consent_management.consent_management.api.auth import auth_required

from compliance_360.schemas.facility_standards import HealthFacilityType, HealthFacilityTypeResponse
from compliance_360.schemas.format_response import api_response_formatter
from compliance_360.utils.apply_encryption import PIIEncryptionDecryption
from compliance_360.utils.common import parse_param
from compliance_360.utils.settings import regex_search


@frappe.whitelist(methods=["POST"])
@auth_required()
def create_health_facility_type(**kwargs):
	"""
	Create a health facility type.
	"""

	if not kwargs:
		frappe.local.response["http_status_code"] = 400
		frappe.local.response["error"] = "Missing mandatory request parameters"
		return

	if isinstance(kwargs, str):
		kwargs = frappe.parse_json(kwargs)

	# Request params
	debug_mode = parse_param(kwargs.get("debug_mode"))
	facility_type_name = parse_param(kwargs.get("facility_type_name"), preserve_case=True)

	if not facility_type_name:
		frappe.local.response["http_status_code"] = 400
		frappe.local.response["error"] = "Missing required request parameters"
		return

	description = parse_param(kwargs.get("description"), preserve_case=True)
	if not description:
		frappe.local.response["http_status_code"] = 400
		frappe.local.response["error"] = "Missing required request parameters"
		return

	registration_fee = parse_param(kwargs.get("registration_fee"), preserve_case=True)
	annual_fee = parse_param(kwargs.get("annual_fee"), preserve_case=True)
	is_archived = parse_param(kwargs.get("is_archived"), preserve_case=True)

	agent = frappe.request.headers.get("X-HIE-AGENT")

	if not agent:
		frappe.local.response["http_status_code"] = 401
		frappe.local.response["error"] = "unable to authorize request"
		return

	try:
		# Check if license type exists
		if frappe.db.exists("Health Facility Type", {"facility_type_name": facility_type_name}):
			frappe.local.response["http_status_code"] = 409
			frappe.local.response["error"] = f"Health Facility type: '{facility_type_name}' already exists"
			return

		# Create a new license type
		config_doc = frappe.new_doc("Regulator Configuration Settings")
		config_doc.append(
			"health_facility_types",
			HealthFacilityType(
				facility_type_name=facility_type_name,
				description=description,
				registration_fee=registration_fee,
				annual_fee=annual_fee,
				is_archived=is_archived,
			),
		)

		config_doc.insert()

		if not debug_mode:
			try:
				response = PIIEncryptionDecryption(
					payload=f"Created Health Facility Type: {config_doc.health_facility_types[0].get('facility_type_name', None)}",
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
				data=f"Created Health Facility Type: {config_doc.health_facility_types[0].get('facility_type_name', None)}",
				status_code=201,
			)
	except frappe.ValidationError:
		frappe.local.response["http_status_code"] = 409
		frappe.local.response["error"] = "Unexpected error occurred. Please try again!."
		return
	except Exception as e:
		frappe.local.response["http_status_code"] = 500
		frappe.local.response["error"] = f"Unable to Create Health Facility Type: {e!s}"
		return


@frappe.whitelist(methods=["GET"])
@auth_required()
def fetch_health_facility_types(**kwargs):
	"""Fetch all health facility types."""

	if isinstance(kwargs, str):
		kwargs = frappe.parse_json(kwargs)

	try:
		debug_mode = parse_param(kwargs.get("debug_mode"), 0)
		config = frappe.get_doc("Regulator Configuration Settings")
		page = parse_param(kwargs.get("page"), 1)
		page_size = parse_param(kwargs.get("page_size"), 5)
		return_to_function = parse_param(kwargs.get("return_to_function"), 0)
		facility_health_types = config.health_facility_types

		# Filters
		filters = {}
		if "facility_type_name" in kwargs:
			filters["facility_type_name"] = kwargs.get("facility_type_name")
		if "description" in kwargs:
			filters["description"] = kwargs.get("description")
		if "is_archived" in kwargs:
			filters["is_archived"] = kwargs.get("is_archived")

		if filters:
			for filter, value in filters.items():
				if "is_archived" == filter:
					facility_health_types = [
						facility_type
						for facility_type in facility_health_types
						if int(facility_type.get("is_archived", 0)) == int(value)
					]

				if "facility_type_name" == filter or "description" == filter:
					facility_health_types = regex_search(
						facility_health_types,
						f"{filters.get('facility_type_name', '')}{filters.get('description', '')}",
						["facility_type_name", "description"],
					)

		start = (page - 1) * page_size
		end = start + page_size

		agent = frappe.request.headers.get("X-HIE-AGENT")
		if not agent:
			frappe.local.response["http_status_code"] = 401
			frappe.local.response["error"] = "Unable to authorize Request"
			return

		options = []
		for row in facility_health_types:
			item = HealthFacilityTypeResponse(
				id=row.get("name"),
				name=row.get("facility_type_name"),
				description=row.get("description"),
				registration_fee=row.get("registration_fee", None),
				annual_fee=row.get("annual_fee", None),
				is_archived=parse_param(row.get("is_archived"), 0),
			)
			options.append(item)

		if return_to_function:
			return options

		if debug_mode:
			return api_response_formatter(
				success=True,
				data=options[start:end],
				pagination=dict(
					current_page=page,
					page_size=page_size,
					start=start,
					end=min(end, len(options)),
					count=len(options),
				),
				status_code=200,
			)

		response = PIIEncryptionDecryption(payload=options[start:end], agent=agent).encrypt_payload()
		return api_response_formatter(
			success=True,
			data=response,
			status_code=200,
			pagination=dict(
				current_page=page,
				page_size=page_size,
				start=start,
				end=min(end, len(options)),
				count=len(options),
			),
		)
	except Exception as e:
		return api_response_formatter(
			success=False, message=f"Unexpected error occurred. Please try again!: {e!s}", status_code=500
		)
