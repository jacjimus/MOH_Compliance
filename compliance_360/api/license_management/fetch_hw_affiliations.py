from itertools import islice
from typing import Any

import frappe
from consent_management.consent_management.api.auth import auth_required

from compliance_360.schemas.affiliations import AffiliationsResponse
from compliance_360.schemas.format_response import api_response_formatter
from compliance_360.utils.apply_encryption import PIIEncryptionDecryption
from compliance_360.utils.common import parse_param
from compliance_360.utils.licenses import get_count_rbaced

AFFILIATIONS_DOCTYPE = "Professional Affiliation"
FACILITY_DOCTYPE = "Facility Record"
PROFESSIONAL_DOCTYPE = "Professional Record"


@frappe.whitelist()
@auth_required()
def fetch_professional_affiliations(**kwargs) -> dict[str, Any]:
	global hps
	if isinstance(kwargs, str):
		kwargs = frappe.parse_json(kwargs)
	hp_filters = {}
	allowed_filters = [
		"registration_number",
		"license_number",
		"identification_number",
		"type_of_practice",
		"speciality",
	]
	for key in allowed_filters:
		if key in kwargs and kwargs.get(key) not in (None, ""):
			hp_filters[key] = parse_param(kwargs.get(key), preserve_case=True)

	page = parse_param(kwargs.get("page"), 1)
	page_size = parse_param(kwargs.get("page_size"), 10)
	# start = (page - 1) * page_size
	# end = start + page_size
	debug_mode = int(kwargs.get("debug_mode") or 0)
	agent = frappe.request.headers.get("X-HIE-AGENT")

	# Get matching health professionals (lightweight)

	aff_filters: dict[str, Any] = {}
	hps = frappe.get_list(
		PROFESSIONAL_DOCTYPE,
		filters=hp_filters,
		fields=["name", "registration_number"],
	)
	if hps:
		hp_list = [row.get("registration_number") for row in hps if row.get("registration_number")]
		aff_filters = {"health_worker": ["in", hp_list]}
	if "health_facility" in kwargs and kwargs.get("health_facility") not in (None, ""):
		aff_filters["health_facility"] = kwargs.get("health_facility")

	# default to no affiliation filter; if hp_names is present, filter affiliations by health_professional

	offset = (max(int(page), 1) - 1) * int(page_size)
	# return aff_filters

	# Fetch affiliation rows (lightweight)
	affiliations = frappe.get_list(
		AFFILIATIONS_DOCTYPE,
		filters=aff_filters,
		fields=[
			"health_worker",
			"health_facility",
			"role",
			"start_date",
			"end_date",
			"name",
			"affiliation_status",
			"employment_type",
		],
		order_by="start_date desc, name desc",
		limit_start=offset,
		page_length=int(page_size),
	)

	# Build maps for quick lookup
	def _chunked(iterable, size=1000):
		it = iter(iterable)
		while True:
			chunk = list(islice(it, size))
			if not chunk:
				break
			yield chunk

	# collect registration keys from fetched affiliation rows
	hp_keys = {a.get("health_worker") for a in affiliations if a.get("health_worker")}
	hf_keys = {a.get("health_facility") for a in affiliations if a.get("health_facility")}
	# build health professional map in batches (keyed by registration_number and fallback to doc name)
	hp_map: dict[str, dict] = {}
	if hp_keys:
		for chunk in _chunked(hp_keys, 1000):
			profs = frappe.get_list(
				PROFESSIONAL_DOCTYPE,
				filters={"registration_number": ["in", list(chunk)]},
				fields=[
					"name",
					"first_name",
					"last_name",
					"registration_number",
					"specialty",
					"type_of_practice",
					"professional_cadre",
				],
			)
			for p in profs:
				key = p.get("registration_number") or p.get("name")
				hp_map[key] = {
					"name": p.get("name"),
					"first_name": p.get("first_name"),
					"last_name": p.get("last_name"),
					"registration_number": p.get("registration_number"),
					"specialty": p.get("specialty"),
					"type_of_practice": p.get("type_of_practice"),
					"professional_cadre": p.get("professional_cadre"),
				}

	# build facility map in batches (keyed by registration_number and fallback to doc name)
	hf_map: dict[str, dict] = {}
	if hf_keys:
		for chunk in _chunked(hf_keys, 1000):
			facilities = frappe.get_list(
				FACILITY_DOCTYPE,
				filters={"registration_number": ["in", list(chunk)]},
				fields=[
					"name",
					"facility_name",
					"registration_number",
					"facility_code",
					"keph_level",
					"facility_type",
				],
			)
			for f in facilities:
				key = f.get("registration_number") or f.get("name")
				hf_map[key] = {
					"name": f.get("name"),
					"facility_name": f.get("facility_name"),
					"registration_number": f.get("registration_number"),
					"facility_code": f.get("facility_code"),
					"keph_level": f.get("keph_level"),
					"facility_type": f.get("facility_type"),
				}

	facility_names = {a.get("health_facility") for a in affiliations if a.get("health_facility")}
	for fn in facility_names:
		try:
			# get_doc is used to retrieve relevant fields; adjust field names if needed
			doc = frappe.get_doc(FACILITY_DOCTYPE, fn)
			hf_map[fn] = {
				"name": doc.name,
				"hf_registration_number": doc.get("registration_number") or doc.get("hf_registration_number"),
				"facility_name": doc.get("facility_name")
				or doc.get("facility record")
				or doc.get("title")
				or doc.get("name"),
				"facility_code": doc.get("facility_code"),
				"keph_level": doc.get("keph_level"),
				"facility_type": doc.get("facility_type"),
			}
		except frappe.DoesNotExistError:
			hf_map[fn] = {"name": fn}

	# Serialize fetched affiliations into response list
	response_data = []
	for a in affiliations:
		hp_key = a.get("health_worker")
		hf_key = a.get("health_facility")

		hp = hp_map.get(hp_key, {})
		hf = hf_map.get(hf_key, {})

		# Serialize each affiliation row using hp_map and hf_map
		response_data.append(
			{
				"id": a.get("name"),
				"role": a.get("role"),
				"start_date": a.get("start_date"),
				"affiliation_status": a.get("affiliation_status"),
				"employment_type": a.get("employment_type"),
				"end_date": a.get("end_date"),
				"health_professional": {
					"id": hp.get("name"),
					"registration_number": hp.get("registration_number"),
					"first_name": hp.get("first_name"),
					"last_name": hp.get("last_name"),
					"type_of_practice": hp.get("type_of_practice"),
					"specialty": hp.get("specialty"),
					"professional_cadre": hp.get("professional_cadre"),
				},
				"health_facility": {
					"id": hf.get("name"),
					"registration_number": hf.get("registration_number") or hf.get("hf_registration_number"),
					"facility_name": hf.get("facility_name") or hf.get("name"),
					"facility_code": hf.get("facility_code"),
					"keph_level": hf.get("keph_level"),
					"facility_type": hf.get("facility_type"),
				},
			}
		)

		# When we're at the last item, wrap the list into the AffiliationsResponse schema
		# and include pagination metadata so subsequent code can encrypt/return it.
		if a is affiliations[-1]:
			try:
				total_count = get_count_rbaced(AFFILIATIONS_DOCTYPE, aff_filters)
			except Exception:
				# fallback to the items collected so far if counting fails
				total_count = None

			current_page = int(page)
			current_page_size = int(page_size)
			start = offset
			# end is offset + number of items returned on this page
			end = offset + len(response_data)

			count = total_count if total_count is not None else (start + len(response_data))

			pagination = {
				"current_page": current_page,
				"page_size": current_page_size,
				"start": start,
				"end": end,
				"count": count,
			}

			# Validate/structure response with Pydantic schema
			try:
				payload = AffiliationsResponse(affiliations=response_data, pagination=pagination)
				# replace response_data with the validated dict payload for downstream use
				response_data = payload.dict()
			except Exception:
				# If validation fails, fall back to an unvalidated payload shape
				response_data = {"affiliations": response_data, "pagination": pagination}

	# Build response payload including affiliations and count

	try:
		if debug_mode:
			return api_response_formatter(success=True, data=response_data, status_code=200)

		if not agent:
			frappe.local.response["http_status_code"] = 401
			frappe.local.response["error"] = "Failed to authorize the request."
			return

		encrypted_response = PIIEncryptionDecryption(payload=response_data, agent=agent).encrypt_payload()

		return api_response_formatter(success=True, data=encrypted_response, status_code=200)

	except Exception as e:
		frappe.log_error("Dashboard license metrics error", str(e))
		frappe.local.response["http_status_code"] = 500
		frappe.local.response["error"] = "Unexpected error occurred. Please try again!"
		return
