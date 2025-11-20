import re

import frappe
from consent_management.consent_management.api.auth import auth_required

from compliance_360.schemas.format_response import api_response_formatter
from compliance_360.schemas.license_types import ProfessionalLicenseType, ProfessionalLicenseTypeResponse
from compliance_360.utils.apply_encryption import PIIEncryptionDecryption
from compliance_360.utils.common import parse_param


def regex_search(items, query):
	# Convert query into keywords for regex
	words = query.split()
	pattern = "|".join(map(re.escape, words))

	regex = re.compile(pattern, re.IGNORECASE)

	results = []
	for item in items:
		combined_text = f"{item.get('license_name', '')}{item.get('description', '')}"

		if regex.search(combined_text):
			results.append(item)

	return results


@frappe.whitelist()
@auth_required()
def create_professional_license_type(**kwargs):
	"""
	Create a new professional license type.
	"""

	if not kwargs:
		frappe.local.response["http_status_code"] = 400
		frappe.local.response["error"] = "Missing mandatory request parameters"
		return

	if isinstance(kwargs, str):
		kwargs = frappe.parse_json(kwargs)

	# Request params
	debug_mode = parse_param(kwargs.get("debug_mode"))

	license_name = parse_param(kwargs.get("name"), preserve_case=True)

	if not license_name:
		frappe.local.response["http_status_code"] = 400
		frappe.local.response["error"] = "Missing required request parameters"
		return
	description = parse_param(kwargs.get("description"), preserve_case=True)

	if not description:
		frappe.local.response["http_status_code"] = 400
		frappe.local.response["error"] = "Missing required request parameters"
		return

	cadres = parse_param(kwargs.get("applicable_cadres"), preserve_case=True)
	qualification = parse_param(kwargs.get("qualifications_required"), preserve_case=True)
	minimum_points_required = parse_param(kwargs.get("minimum_cpd_credits"), preserve_case=True)
	duration = parse_param(kwargs.get("duration"), preserve_case=False)
	duration_type = parse_param(kwargs.get("duration_type"), preserve_case=False)
	license_fees = parse_param(kwargs.get("license_fees"), preserve_case=True)
	renewable = parse_param(kwargs.get("renewable"), 0, preserve_case=True)
	is_archived = parse_param(kwargs.get("is_archived"), 0, preserve_case=True)

	agent = frappe.request.headers.get("X-HIE-AGENT")

	if not agent:
<<<<<<< HEAD
		frappe.local.response["http_status_code"] = 401
		frappe.local.response["error"] = "unable to authorize request"
=======
		frappe.local.response["http_status_code"] = 400
		frappe.local.response["error"] = "Agent Missing in Request Headers"
>>>>>>> 9c4262d (Fix: corrected the response status codes)
		return

	try:
		# Check if license type exists
		if frappe.db.exists("Professional License Type", {"license_name": license_name}):
			frappe.local.response["http_status_code"] = 409
			frappe.local.response["error"] = f"Professional license type '{license_name}' already exists"
			return

		# Create a new license type
		config_doc = frappe.new_doc("Regulator Configuration Settings")
		cadres = ", ".join(cadres) if cadres else None
		config_doc.append(
			"professional_license_type",
			ProfessionalLicenseType(
				license_name=license_name,
				description=description,
				cadres=cadres,
				qualification=qualification,
				minimum_points_required=minimum_points_required,
				duration=duration.title() if duration else None,
				duration_type=duration_type.title() if duration_type else None,
				license_fees=license_fees,
				renewable=renewable,
				is_archived=is_archived,
			),
		)

		config_doc.insert()

		if not debug_mode:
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


@frappe.whitelist()
@auth_required()
def fetch_professional_license_types(**kwargs):
	"""Fetch all professional license types."""

	if isinstance(kwargs, str):
		kwargs = frappe.parse_json(kwargs)

	try:
		debug_mode = parse_param(kwargs.get("debug_mode"), 0)
		config = frappe.get_doc("Regulator Configuration Settings")
		page = parse_param(kwargs.get("page"), 1)
		page_size = parse_param(kwargs.get("page_size"), 5)
		return_to_function = parse_param(kwargs.get("return_to_function"), 0)
		professional_license_types = config.professional_license_type

		# Filters
		filters = {}
		if "name" in kwargs:
			filters["license_name"] = kwargs.get("name")
		if "description" in kwargs:
			filters["description"] = kwargs.get("description")
		if "is_archived" in kwargs:
			filters["is_archived"] = kwargs.get("is_archived")
		if "renewable" in kwargs:
			filters["renewable"] = kwargs.get("renewable")

		if filters:
			for filter, value in filters.items():
				if "renewable" == filter:
					professional_license_types = [
						license_type
						for license_type in config.professional_license_type
						if int(license_type.get("renewable", 0)) == int(value)
					]

				if "is_archived" == filter:
					professional_license_types = [
						license_type
						for license_type in professional_license_types
						if int(license_type.get("is_archived", 0)) == int(value)
					]

				if "license_name" == filter or "description" == filter:
					professional_license_types = regex_search(
						professional_license_types,
						f"{filters.get('license_name', '')}{filters.get('description', '')}",
					)

		start = (page - 1) * page_size
		end = start + page_size

		agent = frappe.request.headers.get("X-HIE-AGENT")
		if not agent:
			frappe.local.response["http_status_code"] = 400
			frappe.local.response["error"] = "Missing X-HIE-AGENT header"
			return

		options = []
		for row in professional_license_types:
			cadres = row.get("cadres").split(", ") if row.get("cadres", None) else []
			item = ProfessionalLicenseTypeResponse(
				name=row.get("license_name", None),
				description=row.get("description", None),
				applicable_cadres=cadres,
				qualifications_required=row.get("qualification", None),
				minimum_cpd_credits=parse_param(row.get("minimum_points_required", None), 0),
				duration=row.get("duration", None),
				duration_type=row.get("duration_type", None),
				license_fees=row.get("license_fees", None),
				renewable=row.get("renewable"),
				is_archived=row.get("is_archived"),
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
		if not agent:
			frappe.local.response["http_status_code"] = 400
			frappe.local.response["error"] = "Failed to authorize the request."
			return
		response = PIIEncryptionDecryption(payload=options, agent=agent).encrypt_payload()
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


@frappe.whitelist()
@auth_required()
def update_professional_license_type(**kwargs):
	"""
	Update professional license type.
	"""

	if not kwargs:
		frappe.local.response["http_status_code"] = 400
		frappe.local.response["error"] = "Missing mandatory request parameters"
		return

	if isinstance(kwargs, str):
		kwargs = frappe.parse_json(kwargs)

	# Request params
	debug_mode = parse_param(kwargs.get("debug_mode"))

	license_name = parse_param(kwargs.get("name"), preserve_case=True)

	if not license_name:
		frappe.local.response["http_status_code"] = 400
		frappe.local.response["error"] = "Missing required request parameters"
		return
	description = parse_param(kwargs.get("description"), preserve_case=True)

	if not description:
		frappe.local.response["http_status_code"] = 400
		frappe.local.response["error"] = "Missing required request parameters"
		return

	cadres = parse_param(kwargs.get("applicable_cadres"), preserve_case=True)
	qualification = parse_param(kwargs.get("qualifications_required"), preserve_case=True)
	minimum_points_required = parse_param(kwargs.get("minimum_cpd_credits"), preserve_case=True)
	duration = parse_param(kwargs.get("duration"), preserve_case=False)
	duration_type = parse_param(kwargs.get("duration_type"), preserve_case=False)
	license_fees = parse_param(kwargs.get("license_fees"), preserve_case=True)
	renewable = parse_param(kwargs.get("renewable"), 0, preserve_case=True)
	is_archived = parse_param(kwargs.get("is_archived"), 0, preserve_case=True)

	agent = frappe.request.headers.get("X-HIE-AGENT")

	if not agent:
		frappe.local.response["http_status_code"] = 400
		frappe.local.response["error"] = "Agent Missing in Request Headers"
		return

	try:
		# Check if license type exists
		if not frappe.db.exists("Professional License Type", {"license_name": license_name}):
			frappe.local.response["http_status_code"] = 400
			frappe.local.response["error"] = f"Professional license type '{license_name}' does not exist"
			return

		config_doc = frappe.get_doc("Regulator Configuration Settings")

		# Get professional license type to be update
		[professional_license_type] = [
			license_type
			for license_type in config_doc.get("professional_license_type")
			if license_type.license_name == license_name
		]

		cadres = ", ".join(cadres)

		professional_license_type = ProfessionalLicenseType(
			license_name=license_name,
			description=description if description else professional_license_type.get("description"),
			cadres=cadres if cadres else professional_license_type.get("cadres"),
			qualification=qualification if qualification else professional_license_type.get("qualification"),
			minimum_points_required=minimum_points_required
			if minimum_points_required
			else professional_license_type.get("minimum_points_required"),
			duration=duration.title() if duration else professional_license_type.get("duration"),
			duration_type=duration_type.title()
			if duration_type
			else professional_license_type.get("duration_type"),
			license_fees=license_fees if license_fees else professional_license_type.get("license_fees"),
			renewable=renewable if renewable else professional_license_type.get("renewable"),
			is_archived=is_archived if is_archived else professional_license_type.get("is_archived"),
		)

		for license_type in config_doc.get("professional_license_type"):
			if license_type.license_name == license_name:
				config_doc.remove(license_type)
				config_doc.append("professional_license_type", professional_license_type)
				break

		config_doc.save()

		response = ProfessionalLicenseTypeResponse(
			name=professional_license_type.get("license_name"),
			description=professional_license_type.get("description"),
			applicable_cadres=professional_license_type.get("cadres", "").split(", "),
			qualifications_required=professional_license_type.get("qualification"),
			minimum_cpd_credits=int(professional_license_type.get("minimum_points_required")),
			duration=professional_license_type.get("duration"),
			duration_type=professional_license_type.get("duration_type"),
			license_fees=professional_license_type.get("license_fees"),
			renewable=professional_license_type.get("renewable"),
			is_archived=professional_license_type.get("is_archived"),
		)

		if not debug_mode:
			try:
				response = PIIEncryptionDecryption(
					payload=response,
					agent=agent,
				).encrypt_payload()
				return api_response_formatter(
					success=True,
					data=response,
					status_code=200,
				)
			except Exception as e:
				frappe.local.response["http_status_code"] = 500
				frappe.local.response["error"] = f"Unexpected error occurred. Please try again!. {e!s}"
				return
		else:
			return api_response_formatter(
				success=True,
				data=response,
				status_code=200,
			)
	except frappe.ValidationError:
		frappe.local.response["http_status_code"] = 400
		frappe.local.response["error"] = "Unexpected error occurred. Please try again!."
		return
	except Exception as e:
		frappe.local.response["http_status_code"] = 500
		frappe.local.response["error"] = f"Unable to update professional license type: {e!s}"
		return
