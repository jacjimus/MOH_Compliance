// Copyright (c) 2025, Tiberbu and contributors
// For license information, please see license.txt

// frappe.ui.form.on("License Records", {
// 	refresh(frm) {

// 	},
// });


frappe.ui.form.on("License Records", {
    refresh: function(frm) {
        frappe.call({
            method: "compliance_360.api.configurations.combine_configurations_status",
            callback: function(r) {
                if (r.message) {
                    let {prof_license_status, fac_license_status, license_types, compliance_issue_status, facility_classifications} = r.message;
                    frm.set_df_property("professional_license_status", "options", ["", ...prof_license_status]);
					frm.set_df_property("license_status", "options", ["", ...prof_license_status]);
                    frm.set_df_property("facility_license_status", "options", ["", ...fac_license_status]);
                    frm.set_df_property("license_type", "options", ["", ...license_types]);
                }
            }
        });
    }
});

