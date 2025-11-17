import json

import frappe
from consent_management.consent_management.api.auth import auth_required
from frappe import _


@frappe.whitelist()
@auth_required()
def save_affiliations(**kwargs):
	data = kwargs.get("affiliation") or frappe.local.form_dict.get("affiliation")
	if not data:
		frappe.log_error("Missing 'affiliation' payload", _("Create Affiliation API"))
		frappe.local.response["http_status_code"] = 400
		frappe.local.response["error"] = "Missing 'affiliation' payload"
		return

	# allow client to pass a JSON string or a Python dict
	if isinstance(data, str):
		try:
			affiliation = json.loads(data)
		except Exception:
			frappe.log_error("Invalid JSON for 'affiliation'", _("Create Affiliation API"))
			frappe.local.response["http_status_code"] = 400
			frappe.local.response["error"] = "Invalid JSON for 'affiliation'"
			return
	else:
		affiliation = data

	# ensure affiliation_status defaults to Active for dict payloads
	if isinstance(affiliation, dict):
		affiliation.setdefault("affiliation_status", "Active")

	# Only one affiliation per request is allowed
	if isinstance(affiliation, list | tuple):
		frappe.log_error("Only a single affiliation object is allowed", _("Create Affiliation API"))
		frappe.local.response["http_status_code"] = 400
		frappe.local.response["error"] = "Only a single affiliation object is allowed"
		return

	if not isinstance(affiliation, dict):
		frappe.log_error("Affiliation must be an object", _("Create Affiliation API"))
		frappe.local.response["http_status_code"] = 400
		frappe.local.response["error"] = "Affiliation must be an object"
		return

	# helpers
	def upsert_doc_by_registration(doctype, payload):
		"""
		Upsert Professional Record or Facility Record by registration_number.
		Requires payload to include registration_number.
		Returns dict with doctype, name, action.
		"""
		reg = payload.get("registration_number")
		if not reg:
			frappe.log_error(f"registration_number is required for {doctype}", _("Create Affiliation API"))
			frappe.local.response["http_status_code"] = 400
			frappe.local.response["error"] = f"registration_number is required for {doctype}"
			raise ValueError(f"missing registration_number for {doctype}")

		existing_name = frappe.get_value(doctype, {"registration_number": reg}, "name")
		if existing_name:
			doc = frappe.get_doc(doctype, existing_name)
			for k, v in payload.items():
				if k in ("doctype", "name"):
					continue
				# Basic sanitize for potential path traversal in string fields
				if isinstance(v, str) and (".." in v or v.startswith("/") or v.startswith("~") or "\\" in v):
					frappe.log_error(
						f"Potential path traversal in field '{k}': {v}", _("Create Affiliation API")
					)
					frappe.local.response["http_status_code"] = 400
					frappe.local.response["error"] = f"Invalid value for field '{k}'"
					raise ValueError(f"Invalid value for field '{k}'")
				setattr(doc, k, v)
			doc.save()
			return {"doctype": doctype, "name": doc.name, "action": "updated"}
		else:
			payload_copy = payload.copy()
			payload_copy["doctype"] = doctype
			doc = frappe.get_doc(payload_copy)
			doc.insert()
			return {"doctype": doctype, "name": doc.name, "action": "created"}

	def upsert_affiliation(payload, health_worker_name, health_facility_name):
		"""
		Create or update a Professional Affiliation linking existing Professional Record and Facility Record.
		"""
		try:
			# ensure links are set
			doc_payload = payload.copy()
			doc_payload["doctype"] = "Professional Affiliation"
			doc_payload["health_worker"] = health_worker_name
			doc_payload["health_facility"] = health_facility_name

			# try to find existing affiliation by worker+facility (and start_date if provided)
			match_filters = {"health_worker": health_worker_name, "health_facility": health_facility_name}
			if "start_date" in doc_payload:
				match_filters["start_date"] = doc_payload["start_date"]

			existing = frappe.get_value("Professional Affiliation", match_filters, "name")

			if existing:
				doc = frappe.get_doc("Professional Affiliation", existing)
				for k, v in doc_payload.items():
					if k in ("doctype", "name"):
						continue
					# Basic sanitize for potential path traversal in string fields
					if isinstance(v, str) and (
						".." in v or v.startswith("/") or v.startswith("~") or "\\" in v
					):
						frappe.log_error(
							f"Potential path traversal in field '{k}': {v}", _("Create Affiliation API")
						)
						frappe.local.response["http_status_code"] = 400
						frappe.local.response["error"] = f"Invalid value for field '{k}'"
						raise ValueError(f"Invalid value for field '{k}'")
					setattr(doc, k, v)
				doc.save()
				return {"doctype": "Professional Affiliation", "name": doc.name, "action": "updated"}
			else:
				doc = frappe.get_doc(doc_payload)
				doc.insert()
				return {"doctype": "Professional Affiliation", "name": doc.name, "action": "created"}
		except Exception as e:
			frappe.log_error(f"Failed to upsert Professional Affiliation: {e!s}", _("Create Affiliation API"))
			frappe.local.response["http_status_code"] = 500
			frappe.local.response["error"] = "Failed to upsert Professional Affiliation"
			raise

	results = {"actions": []}

	# Extract nested objects
	prof = (
		affiliation.get("professional")
		or affiliation.get("professional_record")
		or affiliation.get("Professional Record")
	)
	fac = affiliation.get("facility") or affiliation.get("facility_record") or affiliation.get("Facility")

	# Upsert Professional Record if provided
	prof_name = None
	if prof:
		try:
			res = upsert_doc_by_registration("Professional Record", prof)
			results["actions"].append(res)
			prof_name = res["name"]
		except ValueError:
			return

	# Upsert Facility Record if provided
	fac_name = None
	if fac:
		try:
			res = upsert_doc_by_registration("Facility Record", fac)
			results["actions"].append(res)
			fac_name = res["name"]
		except ValueError:
			return

	# For creating/updating the Professional Affiliation, we need both links
	if not prof_name or not fac_name:
		# allow the client to pass links directly as names instead of embedded objects
		if not prof_name:
			# maybe client passed health_worker as link/name
			prof_name = affiliation.get("health_worker")
		if not fac_name:
			fac_name = affiliation.get("health_facility")

	if not prof_name or not fac_name:
		frappe.log_error(
			"Both professional (Professional Record) and facility (Facility Record) are required to create an affiliation",
			_("Create Affiliation API"),
		)
		frappe.local.response["http_status_code"] = 400
		frappe.local.response["error"] = (
			"Both professional and facility are required to create an affiliation"
		)
		return

	# Remove nested professional/facility payloads from affiliation payload so fields don't clash
	aff_payload = {
		k: v
		for k, v in affiliation.items()
		if k
		not in (
			"professional",
			"professional_record",
			"Professional Record",
			"facility",
			"facility_record",
			"Facility",
		)
	}

	try:
		aff_res = upsert_affiliation(aff_payload, prof_name, fac_name)
		results["actions"].append(aff_res)
	except Exception:
		return

	return {"status": "ok", "results": results}
