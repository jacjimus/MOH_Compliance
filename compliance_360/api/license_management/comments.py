from datetime import datetime, timezone
from typing import Any

import frappe
import frappe.utils.data as data_utils
from consent_management.consent_management.api.auth import auth_required

from compliance_360.schemas.format_response import api_response_formatter


@frappe.whitelist()
@auth_required()
def save_comment(license_number: str, comment: str) -> dict[str, str]:
	if not license_number or not comment:
		frappe.local.response["http_status_code"] = 400
		return {"error": "Both license_number and comment are required."}

	if not frappe.db.exists("License Records", license_number):
		frappe.local.response["http_status_code"] = 404
		return {"error": f"License record '{license_number}' does not exist."}

	# Create and persist the comment document
	try:
		comment_doc = frappe.get_doc(
			{
				"doctype": "License Record Comments",
				"reference_doctype": "License Records",
				"license_reference": license_number,
				"comment": comment,
				"comment_type": "Comment",
			}
		)
		comment_doc.insert()
		frappe.db.commit()
	except Exception as e:
		frappe.local.response["http_status_code"] = 500
		return {"error": f"An error occurred while saving the comment: {e!s}"}

	owner = getattr(comment_doc, "owner", None)
	created_by = frappe.get_cached_value("User", owner, "full_name") or owner

	response_data = {
		"license_number": comment_doc.get("licence_reference") or license_number,
		"comment": comment_doc.get("comment"),
		"created_at": time_ago(comment_doc.get("creation")),
		"created_by": created_by,
	}
	return api_response_formatter(success=True, data=response_data, status_code=201)


@frappe.whitelist()
<<<<<<< HEAD
@auth_required()
=======
# @auth_required()
>>>>>>> b6a6f3d (adding license comments pagination)
def fetch_comments(**kwargs) -> dict[str, Any]:
	if isinstance(kwargs, str):
		kwargs = frappe.parse_json(kwargs)

<<<<<<< HEAD
	license_number = kwargs.get("license_number")
	page = kwargs.get("page", 1)
	page_size = kwargs.get("page_size", 5)

	page = int(page) if page is not None else 1
=======
	license_reference = kwargs.get("license_ref")
	page = kwargs.get("page", 1)
	page_size = kwargs.get("page_size", 5)

	# normalize/validate pagination params
	try:
		page = int(page) if page is not None else 1
	except (TypeError, ValueError):
		page = 1
	if page < 1:
		page = 1
>>>>>>> b6a6f3d (adding license comments pagination)

	try:
		page_size = int(page_size) if page_size is not None else 5
	except (TypeError, ValueError):
		page_size = 5
<<<<<<< HEAD

	if not license_number:
		frappe.local.response["http_status_code"] = 400
		return {"error": "License registration no is required."}

	if not frappe.db.exists("License Records", {"name": license_number}):
		frappe.local.response["http_status_code"] = 404
		return {"error": f"License record '{license_number}' does not exist."}

	try:
		total_comments = frappe.db.count(
			"License Record Comments", filters={"licence_reference": license_number}
=======
	# enforce sensible bounds
	if page_size < 1:
		page_size = 1
	if page_size > 100:
		page_size = 100

	if not license_reference:
		frappe.local.response["http_status_code"] = 400
		return {"error": "License registration no is required."}

	if not frappe.db.exists("License Records", {"license_reference": license_reference}):
		frappe.local.response["http_status_code"] = 404
		return {"error": f"License record '{license_reference}' does not exist."}

	try:
		total_comments = frappe.db.count(
			"License Record Comments", filters={"licence_reference": license_reference}
>>>>>>> b6a6f3d (adding license comments pagination)
		)
	except Exception as e:
		frappe.local.response["http_status_code"] = 500
		return {"error": f"An error occurred while counting comments: {e!s}"}

	limit_start = (page - 1) * page_size

	try:
		comments = frappe.get_list(
			"License Record Comments",
			fields=["comment", "creation", "owner"],
<<<<<<< HEAD
			filters={"licence_reference": license_number},
=======
			filters={"licence_reference": license_reference},
>>>>>>> b6a6f3d (adding license comments pagination)
			order_by="creation desc",
			limit_start=limit_start,
			limit_page_length=page_size,
		)
	except Exception as e:
		frappe.local.response["http_status_code"] = 500
		return {"error": f"An error occurred while fetching comments: {e!s}"}

	response_comments = []
	for c in comments:
		created_by = frappe.get_cached_value("User", c.get("owner"), "full_name") or c.get("owner")
		response_comments.append(
			{
				"comment": c.get("comment"),
				"created_at": time_ago(str(c.get("creation"))),
				"created_by": created_by,
			}
		)

	pagination = {
		"page": page,
		"page_size": page_size,
		"count": total_comments,
		"total_pages": (total_comments + page_size - 1) // page_size if page_size else 0,
	}

	return api_response_formatter(
		success=True, data={"comments": response_comments, "pagination": pagination}, status_code=200
	)


def time_ago(dt_str):
	"""Convert a timestamp string to 'X sec/min/hour/day ago'."""
	dt = datetime.strptime(dt_str, "%Y-%m-%d %H:%M:%S.%f")
	now = datetime.now()

	diff = (now - dt).total_seconds()

	if diff < 60:
		sec = int(diff)
		return f"{sec} sec ago" if sec > 0 else "1 sec ago"

	try:
		minutes = float(diff) / 60
	except (TypeError, ValueError):
		# If diff is not a valid number, fall back to 0 minutes to avoid injecting unexpected values
		minutes = 0.0
	if minutes < 60:
		return f"{int(minutes)} min ago"

	hours = diff / 3600
	if hours < 24:
		return f"{int(hours)} hours ago"

	days = diff / 86400
	return f"{int(days)} days ago"
