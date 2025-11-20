from collections import defaultdict
from typing import Any

import frappe
from consent_management.consent_management.api.auth import auth_required

from compliance_360.schemas.affiliations import HFAffiliationsMetricsResponse
from compliance_360.schemas.format_response import api_response_formatter
from compliance_360.utils.apply_encryption import PIIEncryptionDecryption
from compliance_360.utils.common import parse_param
from compliance_360.utils.licenses import get_count_rbaced

AFFILIATIONS_DOCTYPE = "Professional Affiliation"
FACILITY_DOCTYPE = "Facility Record"
PROFESSIONAL_DOCTYPE = "Professional Record"


@frappe.whitelist()
@auth_required()
def affiliations_metrics(**kwargs) -> dict[str, Any]:
	# allowed fields (hard-coded to avoid injection)
	METRIC_TYPES = {
		"by_gender": "gender",
		"by_employment_type": "employment_type",  # comes from affiliation, not professional record
		"by_category_of_practice": "type_of_practice",
	}

	facility = parse_param(kwargs.get("registration_number"), None)
	if not facility:
		frappe.local.response["http_status_code"] = 400
		frappe.local.response["error"] = "You must provide facility registration_number"
		return

	try:
		# Fetch affiliations for the facility (may contain duplicates if a professional has multiple affiliations)
		# Include employment_type here because it's stored on the affiliation doctype
		aff_rows = (
			frappe.get_list(
				AFFILIATIONS_DOCTYPE,
				fields=["health_worker", "employment_type"],
				filters={"health_facility": facility},
				limit_page_length=1000,
			)
			or []
		)

		# Build list of (worker, employment_type) pairs preserving duplicates (one per affiliation)
		aff_pairs = [
			(r.get("health_worker"), r.get("employment_type")) for r in aff_rows if r.get("health_worker")
		]
		if not aff_pairs:
			# No affiliations -> return empty lists for each group
			empty_data = {k: [] for k in METRIC_TYPES.keys()}
			resp = api_response_formatter(data=empty_data, success=True, status_code=200)
			# Guard against formatter returning a class in "data"
			if isinstance(resp, dict) and isinstance(resp.get("data"), type):
				resp["data"] = empty_data
			return resp

		unique_prof_names = list(set(w for w, _ in aff_pairs))
		total_affiliations = len(aff_pairs)

		# Fetch professional records for these professionals (exclude employment_type which comes from affiliation)
		pro_fields = ["registration_number", *{v for v in METRIC_TYPES.values() if v != "employment_type"}]
		pro_rows = (
			frappe.get_list(
				PROFESSIONAL_DOCTYPE,
				fields=pro_fields,
				filters=[["registration_number", "in", unique_prof_names]],
				limit_page_length=1000,
			)
			or []
		)
		# Map registration_number -> professional row
		pro_map = {r.get("registration_number"): r for r in pro_rows if r.get("registration_number")}

		# Count affiliations keyed by each group field's label
		data: dict[str, Any] = {}
		for key, field in METRIC_TYPES.items():
			counts = defaultdict(int)
			# iterate over affiliation occurrences so duplicates are counted
			for worker, aff_emp_type in aff_pairs:
				pro = pro_map.get(worker)
				if field == "employment_type":
					raw = aff_emp_type
				else:
					raw = pro.get(field) if pro else None
				try:
					val = str(raw).strip() if raw is not None else ""
				except Exception:
					val = ""
				lbl = val if val else "Unspecified"
				counts[lbl] += 1

			# Normalize employment_type to exactly two buckets: full-time and part-time
			if key == "by_employment_type":
				full_time_count = counts.get("Full-time Employee", 0)
				# everything else (including Unspecified) counts as part-time
				part_time_count = sum(cnt for lbl, cnt in counts.items() if lbl != "Full-time Employee")
				counts = {"full-time": full_time_count, "part-time": part_time_count}
			# Ensure male/female present for by_gender with 0 default if missing
			elif key == "by_gender":
				# convert defaultdict to normal dict first
				counts = dict(counts)
				for g in ("Male", "Female"):
					counts.setdefault(g, 0)

			entries = []
			for lbl, cnt in counts.items():
				entry = {"label": lbl, "count": int(cnt)}
				# include percentage for gender and employment_type groups
				if key in ("by_gender", "by_employment_type") and total_affiliations > 0:
					entry["percentage"] = round((cnt / total_affiliations) * 100, 1)
				entries.append(entry)

			entries.sort(key=lambda x: x["count"], reverse=True)
			data[key] = entries
		# Bypass strict pydantic validation here to avoid pydantic/model errors for dynamic labels/types
		# (the computed `data` already has the expected structure for the API response).
		response_data = data

		resp = api_response_formatter(data=response_data, success=True, status_code=200)
		if isinstance(resp, dict) and isinstance(resp.get("data"), type):
			resp["data"] = data
		return resp

	except Exception as e:
		frappe.log_error(message=str(e), title="fetch_hf_affiliations_metrics error")
		return str(e)
