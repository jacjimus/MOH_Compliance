// Copyright (c) 2025, Tiberbu and contributors
// For license information, please see license.txt

// frappe.ui.form.on("Compliance Issue", {
// 	refresh(frm) {

// 	},
// });

frappe.ui.form.on("Compliance Issue", {
    refresh: function (frm) {
        frappe.call({
            method: "compliance_360.api.configurations.combine_configurations_status",
            callback: function (r) {
                if (r.message) {
                    let response = r.message;
                    frm.set_df_property("issue_status", "options", [
                        "",
                        ...response["compliance_issue_status"],
                    ]);
                    frm.set_df_property("non_compliance_type", "options", [
                        "",
                        ...response["non_compliance_type"],
                    ]);
                }
            },
        });
    },
});
