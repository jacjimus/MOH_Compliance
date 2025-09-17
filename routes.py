from frappe import _

app_name = "compliance_360"
app_title = "Compliance 360"
app_publisher = "James"
app_description = "Compliance 360 APIs"
app_email = "suport@tiberbu.com"
app_license = "MIT"

# 👇 Register your API routes here
api_routes = [
    {
        "method": "GET",
        "route": "c360/v1/dashboard",
        "handler": "compliance_360.api.v1.dashboard.get_dashboard_data",
    }
]
