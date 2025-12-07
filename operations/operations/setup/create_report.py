# Copyright (c) 2025, Operations and contributors
# Script to create Machine Maintenance Report

import frappe

def create_report():
	"""Create Machine Maintenance Report"""
	
	# Check if report already exists
	if frappe.db.exists("Report", "Machine Maintenance Report"):
		frappe.delete_doc("Report", "Machine Maintenance Report", force=1)
	
	# Create report
	report = frappe.get_doc({
		"doctype": "Report",
		"report_name": "Machine Maintenance Report",
		"ref_doctype": "Machine Maintenance",
		"report_type": "Script Report",
		"is_standard": "Yes",
		"module": "Operations"
	})
	
	# Add filters
	filters = [
		{
			"fieldname": "machine",
			"label": "Machine",
			"fieldtype": "Link",
			"options": "Machine"
		},
		{
			"fieldname": "technician",
			"label": "Technician",
			"fieldtype": "Link",
			"options": "Maintenance Employee"
		},
		{
			"fieldname": "status",
			"label": "Status",
			"fieldtype": "Select",
			"options": "\nDraft\nScheduled\nCompleted\nClosed"
		},
		{
			"fieldname": "date_from",
			"label": "Date From",
			"fieldtype": "Date"
		},
		{
			"fieldname": "date_to",
			"label": "Date To",
			"fieldtype": "Date"
		},
		{
			"fieldname": "view_type",
			"label": "View Type",
			"fieldtype": "Select",
			"options": "Detailed\nConsolidated",
			"default": "Detailed"
		}
	]
	
	for filter_data in filters:
		report.append("filters", filter_data)
	
	# Add roles
	report.append("roles", {"role": "System Manager"})
	report.append("roles", {"role": "Operations Manager"})
	report.append("roles", {"role": "Technician"})
	
	report.insert(ignore_permissions=True)
	frappe.db.commit()
	
	frappe.msgprint("Report created successfully!")

if __name__ == "__main__":
	create_report()

