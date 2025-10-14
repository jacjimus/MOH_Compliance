// Copyright (c) 2025, Tiberbu and contributors
// For license information, please see license.txt

// frappe.ui.form.on("Professional License", {
// 	refresh(frm) {

// 	},
// });

frappe.ui.form.on("Professional License", {
    refresh: function(frm) {
        frappe.call({
            method: "compliance_360.api.configurations.combine_configurations_status",
            callback: function(r) {
                if (r.message) {
                    let {prof_license_status, category_of_practice, license_types, compliance_issue_status, facility_classifications} = r.message;
                    frm.fields_dict["licenses"].grid.update_docfield_property(
                        "license_status",
                        "options",
                        ["", ...prof_license_status]
                    );
                    frm.fields_dict["licenses"].grid.update_docfield_property(
                        "category_practice",
                        "options",
                        ["", ...category_of_practice]
                    );

                }
            }
        });
    }
});

// child table hook so new rows also get the updated options
frappe.ui.form.on("License Record", {
    license_record_add: function(frm) {
        frm.trigger("refresh");
        if (frm.doc.parenttype === "Professional License") {
            frm.set_df_property('category_of_practice', 'reqd', 1);
            frm.set_df_property('category_of_practice', 'hidden', 0);
        } else {
            frm.set_df_property('category_of_practice', 'reqd', 0);
            frm.set_df_property('category_of_practice', 'hidden', 1);
        }

    }
});

