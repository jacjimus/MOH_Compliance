// Copyright (c) 2025, Tiberbu and contributors
// For license information, please see license.txt

// frappe.ui.form.on("Professional Record", {
// 	refresh(frm) {

// 	},
// });

frappe.ui.form.on("Professional Record", {
    refresh: function (frm) {
        frappe.call({
            method: "compliance_360.api.configurations.combine_configurations_status",
            callback: function (r) {
                if (r.message) {
                    let response = r.message;
                    frm.fields_dict["licenses"].grid.update_docfield_property(
                        "license_status",
                        "options",
                        ["", ...response["prof_license_status"]]
                    );
                    frm.fields_dict["licenses"].grid.update_docfield_property(
                        "category_of_practice",
                        "options",
                        ["", ...response["category_of_practice"]]
                    );
                }
            },
        });
    },
});
