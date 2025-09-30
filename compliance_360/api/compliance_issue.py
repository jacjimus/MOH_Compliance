import frappe
from frappe import _

@frappe.whitelist()
def fetch_issues():
    user = frappe.session.user

    roles = frappe.get_roles(user)

    if not frappe.has_permission("Compliance Issue", "read", user=user):
        frappe.throw(_("User does not have permissions to fetch compliance issues"), frappe.PermissionError)

    facility = frappe.db.get_value("Facility Owner", user, "facility")

    if not facility:
        frappe.throw(_("User does not belong to any facility"), frappe.PermissionError)

    return frappe.get_all(
        "Compliance Issue",
        filters={"facility_name": facility},   # facility field in Compliance Issue
        fields=["issue_id", "name", "title", "issue_description", "issue_status","date", "created_by",
				"facility_name", "resolution_note"]
    )


def create_issue():
    user = frappe.session.user
    roles = frappe.get_roles(user)
    if not user or "Regulator Admin" not in roles:
        frappe.throw(_("User does not have permissions to raise compliance issue"), frappe.PermissionError)
