// Copyright (c) 2025, Tiberbu and contributors
// For license information, please see license.txt

// frappe.ui.form.on("License Records", {
// 	refresh(frm) {

// 	},
// });

frappe.ui.form.on("License Records", {
	refresh: function (frm) {
		frappe.call({
			method: "compliance_360.api.configurations.combine_configurations_status",
			callback: function (r) {
				if (r.message) {
					let response = r.message;

					frm.set_df_property("license_status", "options", [
						"",
						...response["license_status"],
					]);
					frm.set_df_property("license_type", "options", [
						"",
						...response["license_types"],
					]);
					frm.set_df_property("category_of_practice", "options", [
						"",
						...response["category_of_practice"],
					]);
					frm.set_df_property("payment_status", "options", [
						"",
						...response["payment_status"],
					]);
				}
			},
		});

		frm.fields_dict["facility_affiliations"].grid.update_docfield_property(
			"facility_type",
			"default",
			"Clinic",
		);
	},
	// after_save: function (frm, cdt, cdn) {
	// 	// let row = frappe.get_doc(cdt, cdn);

	// 	// const payload = JSON.stringify(frm.fields_dict["facility_affiliation"]);
	// 	// frappe.throw(cdn);

	// 	frm.fields_dict["facility_affiliations"].grid.update_docfield_property(
	// 		"facility_type",
	// 		"default",
	// 		"Clinic",
	// 	);

	// 	// console.dir(frm.fields_dict.facility_affiliation.grid.doc_fields);
	// },
	//

	// facility_type_add: function (frm, cdt, cdn) {
	// 	frappe.model.set_value(cdt, cdn, "facility_type", "Clinic");
	// },
});
