import frappe

from consent_management.consent_management.api.auth_manager import WebAppAuthTokenManager
from compliance_360.schemas.format_response import api_response_formatter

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
                "We could not process your request. Please try again later."
            )
            return
        company = fetch_company(user= email or user_id) or ""
        access_token = WebAppAuthTokenManager().generate_access_token(
            user_data={"user_id": user_id or email}
        )
        refresh_token = WebAppAuthTokenManager().generate_refresh_token(user_data={"user_id": user_id or email})

        frappe.local.response["http_status_code"] = 200
        return api_response_formatter(success=True, data = dict(user_exists = True, access_token = access_token, refresh_token = refresh_token, regulatory_body = company), status_code=200)

    except Exception:
        frappe.log_error(frappe.get_traceback(), "Validate Function Error")
        frappe.local.response["http_status_code"] = 500
        frappe.local.response["error"] = "Unexpected server error occurred."
        return
    
# Generate Refresh token from access token
@frappe.whitelist()
def access_token_from_refresh(**kwargs):
    try:
        res = WebAppAuthTokenManager()
        token = frappe.request.headers.get("X-Refresh-Token")

        if not token:
            frappe.local.response["http_status_code"] = 400
            frappe.local.response["error"] = "Missing required fields."
            return
    
        response = res.validate_refresh_token(token = token)
        is_success = response.get("success")

        if not is_success:
            frappe.local.response["http_status_code"] = 401
            frappe.local.response["error"] = "Unathorized request. Please try again."
            return
        
        user_id = response.get("data").get("user_id")

        access_token = WebAppAuthTokenManager().generate_access_token(
            user_data={"user_id": user_id}
        )
        refresh_token = WebAppAuthTokenManager().generate_access_token(
            user_data={"user_id": user_id}
        )
        return api_response_formatter(success=True, data=dict(access_token = access_token, refresh_token = refresh_token), status_code=200)

    except Exception:
        frappe.local.response["http_status_code"] = 500
        return api_response_formatter(success=False, status_code=500, message="Unexpected error occurred. Please try again.")
    
def fetch_company(user):
    default_company = frappe.db.get_value("User Permission", dict(allow = "Company", user = user), "for_value")
    return default_company