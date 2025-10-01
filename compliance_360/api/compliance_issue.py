import frappe
from frappe import _
from compliance_360.schemas.example_schema import api_response

@frappe.whitelist()
def fetch_issues():
    
    records = frappe.get_all(
        "Compliance Issue",
        fields=["*"]
    )
    return api_response(data=dict(response=records), status=200)


def create_issue():
    user = frappe.session.user
    roles = frappe.get_roles(user)
    if not user or "Regulator Admin" not in roles:
        frappe.throw(_("User does not have permissions to raise compliance issue"), frappe.PermissionError)

