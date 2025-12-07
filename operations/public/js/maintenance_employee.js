// Copyright (c) 2025, Operations and contributors
// For license information, please see license.txt

frappe.ui.form.on('Maintenance Employee', {
	onload: function(frm) {
		// If system_user exists, make password field optional for updates
		if (frm.doc.system_user && !frm.is_new()) {
			frm.set_df_property('password', 'reqd', 0);
		}
	},
	
	refresh: function(frm) {
		// Show message if user is already created
		if (frm.doc.system_user) {
			frappe.msgprint({
				message: __('System User: {0} is linked to this employee', [frm.doc.system_user]),
				indicator: 'blue'
			});
		}
	},
	
	user_role: function(frm) {
		// Validate role exists
		if (frm.doc.user_role) {
			frappe.db.get_value('Role', frm.doc.user_role, 'name', (r) => {
				if (!r || !r.name) {
					frappe.msgprint({
						message: __('Role "{0}" does not exist. Please create it first using the setup script.', [frm.doc.user_role]),
						indicator: 'red'
					});
				}
			});
		}
	}
});

