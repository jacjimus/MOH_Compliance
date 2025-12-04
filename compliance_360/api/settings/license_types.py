import frappe
from consent_management.consent_management.api.auth import auth_required

from compliance_360.api.settings.config import fetch_professional_cadres
from compliance_360.api.settings.facility_standards import fetch_health_facility_types
from compliance_360.schemas.format_response import api_response_formatter
from compliance_360.schemas.license_types import (
	FacilityLicenseType,
	FacilityLicenseTypeResponse,
	ProfessionalLicenseType,
	ProfessionalLicenseTypeResponse,
)
from compliance_360.utils.apply_encryption import PIIEncryptionDecryption
from compliance_360.utils.common import parse_param
from compliance_360.utils.settings import regex_search


@frappe.whitelist(methods=["POST"])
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
		frappe.local.response["http_status_code"] = 401
		frappe.local.response["error"] = "Unable to authorize Request"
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
			"professional_license_types",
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
					payload=f"Created professional license type: {config_doc.professional_license_types[0].get('license_name', None)}",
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
				data=f"Created professional license type: {config_doc.professional_license_types[0].get('license_name', None)}",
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


@frappe.whitelist(methods=["GET"])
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
		professional_license_types = config.professional_license_types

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
						for license_type in config.professional_license_types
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
						["license_name", "description"],
					)

		start = (page - 1) * page_size
		end = start + page_size

		agent = frappe.request.headers.get("X-HIE-AGENT")
		if not agent:
			frappe.local.response["http_status_code"] = 401
			frappe.local.response["error"] = "Unable to authorize Request"
			return

		options = []
		professional_cadres = fetch_professional_cadres(debug_mode=1, return_to_function=1) or []

		for row in professional_license_types:
			cadres_list = row.get("cadres").split(", ") if row.get("cadres", None) else []
			cadres = []
			for cadre in cadres_list:
				for cadre_item in professional_cadres:
					if cadre.lower().strip() == cadre_item.get("designation").lower().strip():
						cadres.append(dict(id=cadre_item.get("id"), name=cadre_item.get("designation")))

			item = ProfessionalLicenseTypeResponse(
				id=row.get("name"),
				name=row.get("license_name"),
				description=row.get("description"),
				duration_type=row.get("duration_type", None),
				duration=row.get("duration", None),
				license_fees=row.get("license_fees", None),
				qualifications=row.get("qualification", None),
				minimum_cpd_credits=parse_param(row.get("minimum_points_required", None), 0),
				applicable_cadres=cadres,
				is_renewable=row.get("renewable"),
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


@frappe.whitelist(methods=["PUT"])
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


@frappe.whitelist(methods=["POST"])
@auth_required()
def create_facility_license_type(**kwargs):
	"""
	Create a new facility license type.
	"""

	if not kwargs:
		frappe.local.response["http_status_code"] = 400
		frappe.local.response["error"] = "Missing mandatory request parameters"
		return

	if isinstance(kwargs, str):
		kwargs = frappe.parse_json(kwargs)

	# Request params
	debug_mode = parse_param(kwargs.get("debug_mode"))

	license_name = parse_param(kwargs.get("license_name"), preserve_case=True)
	if not license_name:
		frappe.local.response["http_status_code"] = 400
		frappe.local.response["error"] = "Missing required request parameters"
		return

	description = parse_param(kwargs.get("description"), preserve_case=True)
	if not description:
		frappe.local.response["http_status_code"] = 400
		frappe.local.response["error"] = "Missing required request parameters"
		return

	facility_type = parse_param(kwargs.get("facility_type"), preserve_case=True)
	keph_level = parse_param(kwargs.get("keph_level"), preserve_case=True)
	services_provided = parse_param(kwargs.get("services_provided"), preserve_case=True)
	duration = parse_param(kwargs.get("duration"), preserve_case=False)
	duration_type = parse_param(kwargs.get("duration_type"), preserve_case=False)
	license_fees = parse_param(kwargs.get("license_fees"), preserve_case=True)
	renewable = parse_param(kwargs.get("renewable"), 0, preserve_case=True)
	is_archived = parse_param(kwargs.get("is_archived"), 0, preserve_case=True)

	agent = frappe.request.headers.get("X-HIE-AGENT")

	if not agent:
		frappe.local.response["http_status_code"] = 401
		frappe.local.response["error"] = "Unable to authorize Request"
		return

	try:
		# Check if license type exists
		if frappe.db.exists("Facility License Type", {"license_name": license_name}):
			frappe.local.response["http_status_code"] = 409
			frappe.local.response["error"] = f"Professional license type '{license_name}' already exists"
			return

		# Create a new license type
		config_doc = frappe.new_doc("Regulator Configuration Settings")
		services_provided = ", ".join(services_provided) if services_provided else None
		config_doc.append(
			"facility_license_types",
			FacilityLicenseType(
				license_name=license_name,
				description=description,
				facility_type=facility_type,
				services_provided=services_provided,
				keph_level=keph_level,
				duration=duration.title() if duration else None,
				duration_type=duration_type.title() if duration_type else None,
				license_fees=license_fees,
				renewable=renewable,
				is_archived=is_archived,
			),
		)

		# return config_doc

		config_doc.insert()

		if not debug_mode:
			try:
				response = PIIEncryptionDecryption(
					payload=f"Created facility license type: {config_doc.facility_license_types[0].get('license_name', None)}",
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
				data=f"Created facility license type: {config_doc.facility_license_types[0].get('license_name', None)}",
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


@frappe.whitelist(methods=["GET"])
@auth_required()
def fetch_facility_license_types(**kwargs):
	"""Fetch all facility license types."""

	if isinstance(kwargs, str):
		kwargs = frappe.parse_json(kwargs)

	try:
		debug_mode = parse_param(kwargs.get("debug_mode"), 0)
		config = frappe.get_doc("Regulator Configuration Settings")
		page = parse_param(kwargs.get("page"), 1)
		page_size = parse_param(kwargs.get("page_size"), 5)
		return_to_function = parse_param(kwargs.get("return_to_function"), 0)
		facility_license_types = config.facility_license_types

		# Filters
		filters = {}
		if "name" in kwargs:
			filters["license_name"] = kwargs.get("license_name")
		if "description" in kwargs:
			filters["description"] = kwargs.get("description")
		if "is_archived" in kwargs:
			filters["is_archived"] = kwargs.get("is_archived")
		if "renewable" in kwargs:
			filters["renewable"] = kwargs.get("renewable")

		if filters:
			for filter, value in filters.items():
				if "renewable" == filter:
					facility_license_types = [
						license_type
						for license_type in config.facility_license_types
						if int(license_type.get("renewable", 0)) == int(value)
					]

				if "is_archived" == filter:
					facility_license_types = [
						license_type
						for license_type in facility_license_types
						if int(license_type.get("is_archived", 0)) == int(value)
					]

				if "license_name" == filter or "description" == filter:
					facility_license_types = regex_search(
						facility_license_types,
						f"{filters.get('license_name', '')}{filters.get('description', '')}",
						["license_name", "description"],
					)

		start = (page - 1) * page_size
		end = start + page_size

		agent = frappe.request.headers.get("X-HIE-AGENT")
		if not agent:
			frappe.local.response["http_status_code"] = 401
			frappe.local.response["error"] = "Unable to authorize Request"
			return

		options = []
		facility_types = fetch_health_facility_types(debug_mode=1, return_to_function=1)
		# facility_levels = None  # fetch_health_facility_classification(debug_mode=1, return_to_function=1)

		for row in facility_license_types:
			services_provided = (
				row.get("services_provided").split(", ") if row.get("services_provided", None) else []
			)

			[facility_type] = [
				dict(id=type.get("id"), name=type.get("name"))
				for type in facility_types
				if type.get("name").lower().strip() == row.get("facility_type").lower().strip()
			] or [None]

			[facility_level] = [None]  # [
			# 	dict(id=level.get("id"), name=level.get("name"))
			# 	for level in facility_levels
			# 	if level.get("id") == row.get("keph_level")
			# ] or [None]

			item = FacilityLicenseTypeResponse(
				id=row.get("name"),
				name=row.get("license_name"),
				description=row.get("description"),
				duration_type=row.get("duration_type", None),
				duration=row.get("duration", None),
				license_fees=row.get("license_fees", None),
				facility_type=facility_type if facility_type else row.get("facility_type"),
				facility_level=facility_level if facility_level else row.get("keph_level"),
				provided_services=services_provided,
				is_renewable=row.get("renewable"),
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
