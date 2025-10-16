frappe.ui.form.on("Facility License", {
	refresh: function (frm) {
		frappe.call({
			method: "compliance_360.api.configurations.combine_configurations_status",
			callback: function (r) {
				if (r.message) {
					let response = r.message;

					console.log("Licenses", response)

					frm.fields_dict["facility_licenses"].grid.update_docfield_property(
						"license_status",
						"options",
						["", ...response["license_status"]],
					);
				}
			},
		});
	},
});