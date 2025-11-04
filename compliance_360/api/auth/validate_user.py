import frappe

from consent_management.consent_management.api.auth_manager import WebAppAuthTokenManager
from compliance_360.schemas.format_response import api_response_formatter
from consent_management.consent_management.api.auth import auth_required

@frappe.whitelist()
def check_user(**kwargs):
    payload = kwargs
    payload.pop("cmd", None)

    try:
        user_id = payload.get("user_id")  # username
        email = payload.get("email", "")
        phone = payload.get("phone", "")

        if not user_id and not email:
            frappe.local.response["http_status_code"] = 400
            frappe.local.response["error"] = "Username or Email is required."
            return

        # Find user by username if provided, else by email
        filters = {"username": user_id} if user_id else {"email": email}
        user_record = frappe.get_list("User", filters)

        if not user_record:
            frappe.local.response["http_status_code"] = 404
            frappe.local.response["error"] = (
                "The provided user details do not exist. Kindly contact support for further assistance."
            )
            return
        company = fetch_company(user= email or user_id) or ""
        access_token = WebAppAuthTokenManager().generate_access_token(
            user_data={"user_id": user_id or email}
        )

        frappe.local.response["http_status_code"] = 200
        return api_response_formatter(success=True, data = dict(user_exists = True, token = access_token, regulatory_body = company), status_code=200)

    except Exception:
        frappe.log_error(frappe.get_traceback(), "Validate Function Error")
        frappe.local.response["http_status_code"] = 500
        frappe.local.response["error"] = "Unexpected server error occurred."
        return
    
def fetch_company(user):
    default_company = frappe.db.get_value("User Permission", dict(allow = "Company", user = user), "for_value")
    return default_company