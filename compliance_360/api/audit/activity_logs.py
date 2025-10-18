import json
import frappe
from bs4 import BeautifulSoup

from compliance_360.schemas.activity_logs import ActivityLog, UserActivityLog
from compliance_360.schemas.format_response import api_response_formatter
from compliance_360.utils.common import parse_param

@frappe.whitelist()
def version_logs(**kwargs):
    logs = frappe.get_list("Version", fields = ["*"])

    formatted_logs = []
    if logs:
        for log in logs:
            id = log.get("name")
            creation_dt = log.get("creation")
            modified_dt = log.get("modified")
            modified_owner = log.get("modified_by")
            docname = log.get("docname")
            # data = json.loads(log.get("data"))
            formatted_logs.append(
                ActivityLog(
                    id = id,
                    document = docname,
                    modifier = modified_owner,
                    creation_dt = creation_dt,
                    modified_dt = modified_dt
                ).model_dump()
            )

    return formatted_logs

@frappe.whitelist()
def user_logs(**kwargs):
    payload = kwargs
    if isinstance(payload, str):
        payload = json.loads(payload)

    status = parse_param(payload.get("status", "")).title()
    operation = parse_param(payload.get("operation", "")).title()

    page = int(parse_param(payload.get("page"), 1))
    page_size = int(parse_param(payload.get("page_size"), 5))
    start = (page - 1) * page_size
    end = start + page_size

    usr_log_filters = {}
    if status:
        usr_log_filters["status"] = status
    if operation:
        usr_log_filters["operation"] = operation
    all_logs = frappe.get_list(
        "Activity Log",
        filters=usr_log_filters,
        pluck = "name",
        order_by="creation desc"
    )

    total_count = len(all_logs)
    logs = frappe.get_list(
        "Activity Log",
        fields=["*"],
        filters=usr_log_filters,
        order_by="creation desc",
        limit_start=start,
        limit_page_length=page_size
    )

    usr_activity_logs = []
    for log in logs:
        usr_activity_logs.append(
            UserActivityLog(
                ip=log.get("ip_address"),
                operation=log.get("operation"),
                status=log.get("status"),
                subject=BeautifulSoup(log.get("subject") or "", "html.parser").get_text(),
                user=log.get("user")
            ).model_dump()
        )

    pagination = dict(
        current_page=page,
        page_size=page_size,
        start=start,
        end=min(end, total_count),
        count=total_count,
    )

    return api_response_formatter(
        success=True,
        data=usr_activity_logs,
        status_code=200,
        pagination=pagination
    )
