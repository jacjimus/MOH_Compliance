frappe.ui.form.on("Facility Record", {
    refresh: function (frm) {
        frappe.call({
            method: "compliance_360.api.configurations.combine_configurations_status",
            callback: function (r) {
                if (r.message) {
                    let response = r.message;

                    // console.log("Configurations", response);

                    // Update license status options in child table
                    frm.fields_dict["facility_licenses"].grid.update_docfield_property(
                        "license_status",
                        "options",
                        ["", ...response["license_status"]]
                    );

                    frm.set_df_property("keph_level", "options", [
                        "",
                        ...response["facility_classifications"],
                    ]);

                    frm.set_df_property("facility_category", "options", [
                        "",
                        ...response["facility_categories"],
                    ]);
                }
            },
        });
    },
});
