app_name = "compliance_360"
app_title = "Compliance 360"
app_publisher = "Tiberbu"
app_description = "Compliance API "
app_email = "support@tiberbu.com"
app_license = "mit"

# Apps
# ------------------

# required_apps = []

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "compliance_360",
# 		"logo": "/assets/compliance_360/logo.png",
# 		"title": "Compliance 360",
# 		"route": "/compliance_360",
# 		"has_permission": "compliance_360.api.permission.has_app_permission"
# 	}
# ]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/compliance_360/css/compliance_360.css"
# app_include_js = "/assets/compliance_360/js/compliance_360.js"

# include js, css files in header of web template
# web_include_css = "/assets/compliance_360/css/compliance_360.css"
# web_include_js = "/assets/compliance_360/js/compliance_360.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "compliance_360/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "compliance_360/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# automatically load and sync documents of this doctype from downstream apps
# importable_doctypes = [doctype_1]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "compliance_360.utils.jinja_methods",
# 	"filters": "compliance_360.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "compliance_360.install.before_install"
# after_install = "compliance_360.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "compliance_360.uninstall.before_uninstall"
# after_uninstall = "compliance_360.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "compliance_360.utils.before_app_install"
# after_app_install = "compliance_360.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "compliance_360.utils.before_app_uninstall"
# after_app_uninstall = "compliance_360.utils.after_app_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "compliance_360.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# Document Events
# ---------------
# Hook on document methods and events

# doc_events = {
# 	"*": {
# 		"on_update": "method",
# 		"on_cancel": "method",
# 		"on_trash": "method"
# 	}
# }
doc_events = {
    "Facility License": {
        "before_save": "compliance_360.compliance_360.doctype.licenses.licenses.set_licenses"
    }
}

# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"compliance_360.tasks.all"
# 	],
# 	"daily": [
# 		"compliance_360.tasks.daily"
# 	],
# 	"hourly": [
# 		"compliance_360.tasks.hourly"
# 	],
# 	"weekly": [
# 		"compliance_360.tasks.weekly"
# 	],
# 	"monthly": [
# 		"compliance_360.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "compliance_360.install.before_tests"

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
#     "frappe.desk.doctype.event.event.get_events": "compliance_360.event.get_events",
# 	 "c360.v1.dashboard": "compliance_360.api.v1.dashboard.get_dashboard_data"
# }

# Route Mapping
# override_whitelisted_methods.update({
#     "api/c360/v1/dashboard": "api/method/compliance_360.api.v1.dashboard.get_dashboard_data"
# })
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "compliance_360.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["compliance_360.utils.before_request"]
# after_request = ["compliance_360.utils.after_request"]

# Job Events
# ----------
# before_job = ["compliance_360.utils.before_job"]
# after_job = ["compliance_360.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"compliance_360.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }
