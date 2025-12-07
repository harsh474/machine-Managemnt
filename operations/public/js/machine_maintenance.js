// Copyright (c) 2025, Operations and contributors
// For license information, please see license.txt

frappe.ui.form.on('Machine Maintenance', {
	onload: function(frm) {
		// Set maintenance date to today for new records
		if (frm.is_new()) {
			frm.set_value('maintenance_date', frappe.datetime.get_today());
		}
		
		// Filter assigned_technician field for Technicians
		if (frappe.user.has_role('Technician') && !frappe.user.has_role('Operations Manager')) {
			// Get current user's employee record
			frappe.call({
				method: 'frappe.client.get_value',
				args: {
					doctype: 'Maintenance Employee',
					filters: {'system_user': frappe.session.user},
					fieldname: 'name'
				},
				callback: function(r) {
					if (r.message && r.message.name) {
						// Set filter to show only current user's employee record
						frm.set_query('assigned_technician', function() {
							return {
								filters: {
									'name': r.message.name
								}
							};
						});
						
						// Auto-set assigned technician if new record
						if (frm.is_new() && !frm.doc.assigned_technician) {
							frm.set_value('assigned_technician', r.message.name);
						}
					}
				}
			});
		} else {
			// For Managers: Show only employees with designation "Technician"
			frm.set_query('assigned_technician', function() {
				return {
					filters: {
						'designation': 'Technician',
						'is_active': 1
					}
				};
			});
		}
		
		// Add Mark Completed button
		if (frm.doc.status === 'Scheduled' && !frm.doc.completion_date) {
			frm.add_custom_button(__('Mark Completed'), function() {
				frm.set_value('status', 'Completed');
				frm.set_value('completion_date', frappe.datetime.get_today());
				frm.save();
			}, __('Actions'));
		}
	},
	
	refresh: function(frm) {
		// Check if overdue
		if (frm.doc.maintenance_date && frm.doc.status !== 'Completed' && frm.doc.status !== 'Closed') {
			let maintenance_date = new Date(frm.doc.maintenance_date);
			let today = new Date();
			today.setHours(0, 0, 0, 0);
			
			if (maintenance_date < today) {
				frm.set_value('is_overdue', 1);
			} else {
				frm.set_value('is_overdue', 0);
			}
		}
		
		// Show/hide Mark Completed button
		frm.page.clear_custom_buttons();
		if (frm.doc.status === 'Scheduled' && !frm.doc.completion_date && !frm.is_new()) {
			frm.add_custom_button(__('Mark Completed'), function() {
				frm.set_value('status', 'Completed');
				frm.set_value('completion_date', frappe.datetime.get_today());
				frm.save();
			}, __('Actions'));
		}
	},
	
	maintenance_date: function(frm) {
		// Check if overdue when date changes
		if (frm.doc.maintenance_date && frm.doc.status !== 'Completed' && frm.doc.status !== 'Closed') {
			let maintenance_date = new Date(frm.doc.maintenance_date);
			let today = new Date();
			today.setHours(0, 0, 0, 0);
			
			if (maintenance_date < today) {
				frm.set_value('is_overdue', 1);
			} else {
				frm.set_value('is_overdue', 0);
			}
		}
	},
	
	status: function(frm) {
		// Clear overdue flag if completed or closed
		if (frm.doc.status === 'Completed' || frm.doc.status === 'Closed') {
			frm.set_value('is_overdue', 0);
		}
	}
});

// Child table events for Maintenance Parts
frappe.ui.form.on('Maintenance Part', {
	item: function(frm, cdt, cdn) {
		let row = locals[cdt][cdn];
		if (row.item) {
			// Fetch item details
			frappe.db.get_value('Maintenance Item', row.item, ['item_name', 'rate'], (r) => {
				if (r) {
					frappe.model.set_value(cdt, cdn, 'item_name', r.item_name);
					frappe.model.set_value(cdt, cdn, 'rate', r.rate);
					// Calculate amount
					if (row.quantity && r.rate) {
						frappe.model.set_value(cdt, cdn, 'amount', row.quantity * r.rate);
					}
					calculate_total_cost(frm);
				}
			});
		}
	},
	
	quantity: function(frm, cdt, cdn) {
		let row = locals[cdt][cdn];
		if (row.quantity && row.rate) {
			frappe.model.set_value(cdt, cdn, 'amount', row.quantity * row.rate);
			calculate_total_cost(frm);
		}
	},
	
	rate: function(frm, cdt, cdn) {
		let row = locals[cdt][cdn];
		if (row.quantity && row.rate) {
			frappe.model.set_value(cdt, cdn, 'amount', row.quantity * row.rate);
			calculate_total_cost(frm);
		}
	},
	
	maintenance_parts_remove: function(frm) {
		calculate_total_cost(frm);
	}
});

// Function to calculate total cost
function calculate_total_cost(frm) {
	let total = 0;
	if (frm.doc.maintenance_parts) {
		frm.doc.maintenance_parts.forEach(function(part) {
			if (part.amount) {
				total += part.amount;
			}
		});
	}
	frm.set_value('total_cost', total);
	frm.refresh_field('total_cost');
}

