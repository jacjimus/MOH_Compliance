frappe.ui.form.on("Facility License", {
    refresh: function(frm) {
        frappe.call({
            method: "compliance_360.api.configurations.combine_configurations_status",
            callback: function(r) {
                if (r.message) {
                    let {prof_license_status, license_type, license_types, compliance_issue_status, facility_classifications} = r.message;
                    frm.fields_dict["facility_licenses"].grid.update_docfield_property(
                        "license_status",
                        "options",
                        ["", ...prof_license_status]
                    );
					frm.fields_dict["facility_licenses"].grid.update_docfield_property(
                        "license_type",
                        "options",
                        ["", ...license_types]
                    );

                }
            }
        });
    }
});

frappe.ui.form.on("License Record", {
    license_record_add: function(frm) {
        frm.trigger("refresh");

    },
	form_render: function(frm) {
		console.log(frm.doc.parenttype);

        if (frm.doc.parenttype === "Facility License") {
            frm.set_df_property('license_type', 'reqd', 0);
            frm.set_df_property('license_type', 'hidden', 1);
        } else {
            frm.set_df_property('license_type', 'reqd', 1);
            frm.set_df_property('license_type', 'hidden', 0);
        }
    }
});
