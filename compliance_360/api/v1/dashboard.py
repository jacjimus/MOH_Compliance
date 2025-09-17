import frappe

"""
Dashboard API
================

API for the Compliance 360 dashboard.

GET /api/method/compliance_360.api.v1.dashboard.get_dashboard_data
---------------------------------------------------------------
Returns the data for the dashboard.
"""


@frappe.whitelist()
def get_dashboard_data():
	return {
		"status": "ok",
		"data": {
		"new_registrations": 765,
		"license_applicants": 3350,
		"health_professionals": 10700,
		"facilities": 1200,
			"notifications": [
				{"title": "230 Licenses Approval", "creation": "2025-09-11 10:28:25" },
				{"title": "533 Licenses pending approval", "creation": "2025-09-11 10:28:25" },
				{"title": "33 Licenses Rejected", "creation": "2025-09-11 10:28:25" },
			]
		}
	}

def get_notifications():
	return []

def get_licenses(**kwargs):
	status = kwargs.get("status", "")
