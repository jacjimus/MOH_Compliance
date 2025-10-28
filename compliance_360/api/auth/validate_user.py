import frappe

from consent_management.consent_management.api.auth_manager import WebAppAuthTokenManager

@frappe.whitelist()
def validate(**kwargs):
    payload = kwargs
    payload.pop("cmd", None)
    return WebAppAuthTokenManager().generate_access_token(user_data=payload)