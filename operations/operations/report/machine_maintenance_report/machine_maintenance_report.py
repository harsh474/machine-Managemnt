# Copyright (c) 2025, Operations and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.utils import getdate, today


def execute(filters=None):
	"""Main function to execute the report"""
	filters = frappe._dict(filters or {})
	
	# Get view type
	view_type = filters.get("view_type", "Detailed")
	
	if view_type == "Consolidated":
		return get_consolidated_data(filters)
	else:
		return get_detailed_data(filters)


def get_columns(filters):
	"""Get columns based on view type"""
	view_type = filters.get("view_type", "Detailed")
	
	if view_type == "Consolidated":
		return [
			{"fieldname": "machine", "label": _("Machine"), "fieldtype": "Link", "options": "Machine", "width": 200},
			{"fieldname": "total_tasks", "label": _("Total Tasks"), "fieldtype": "Int", "width": 100},
			{"fieldname": "total_cost", "label": _("Total Cost"), "fieldtype": "Currency", "width": 150},
			{"fieldname": "last_maintenance", "label": _("Last Maintenance"), "fieldtype": "Date", "width": 150}
		]
	else:
		return [
			{"fieldname": "maintenance_date", "label": _("Date"), "fieldtype": "Date", "width": 120},
			{"fieldname": "name", "label": _("ID"), "fieldtype": "Link", "options": "Machine Maintenance", "width": 120},
			{"fieldname": "machine", "label": _("Machine"), "fieldtype": "Link", "options": "Machine", "width": 150},
			{"fieldname": "technician", "label": _("Technician"), "fieldtype": "Link", "options": "Maintenance Employee", "width": 150},
			{"fieldname": "status", "label": _("Status"), "fieldtype": "Data", "width": 100},
			{"fieldname": "total_cost", "label": _("Cost"), "fieldtype": "Currency", "width": 120},
			{"fieldname": "completion_date", "label": _("Completion"), "fieldtype": "Date", "width": 120}
		]


def get_detailed_data(filters):
	"""Get detailed view data"""
	columns = get_columns(filters)
	
	conditions = build_conditions(filters)
	
	query = """
		SELECT
			mm.maintenance_date,
			mm.name,
			mm.machine,
			mm.assigned_technician as technician,
			mm.status,
			mm.total_cost,
			mm.completion_date,
			mm.is_overdue
		FROM `tabMachine Maintenance` mm
		WHERE mm.docstatus != 2
		{conditions}
		ORDER BY mm.maintenance_date DESC, mm.modified DESC
	""".format(conditions=conditions)
	
	data = frappe.db.sql(query, as_dict=1)
	
	# Apply row highlighting based on status
	for row in data:
		row["_row_color"] = get_row_color(row)
	
	return columns, data


def get_consolidated_data(filters):
	"""Get consolidated view data grouped by machine"""
	columns = get_columns(filters)
	
	conditions = build_conditions(filters)
	
	query = """
		SELECT
			mm.machine,
			COUNT(mm.name) as total_tasks,
			SUM(mm.total_cost) as total_cost,
			MAX(mm.completion_date) as last_maintenance
		FROM `tabMachine Maintenance` mm
		WHERE mm.docstatus != 2
		{conditions}
		GROUP BY mm.machine
		ORDER BY total_cost DESC
	""".format(conditions=conditions)
	
	data = frappe.db.sql(query, as_dict=1)
	
	return columns, data


def build_conditions(filters):
	"""Build SQL conditions from filters"""
	conditions = []
	
	if filters.get("machine"):
		conditions.append(f"mm.machine = '{filters.machine}'")
	
	if filters.get("technician"):
		conditions.append(f"mm.assigned_technician = '{filters.technician}'")
	
	if filters.get("status"):
		conditions.append(f"mm.status = '{filters.status}'")
	
	if filters.get("date_from"):
		conditions.append(f"mm.maintenance_date >= '{filters.date_from}'")
	
	if filters.get("date_to"):
		conditions.append(f"mm.maintenance_date <= '{filters.date_to}'")
	
	# Apply permission filters for Technicians
	if "Technician" in frappe.get_roles(frappe.session.user) and "Operations Manager" not in frappe.get_roles(frappe.session.user):
		employee = frappe.db.get_value("Maintenance Employee", {"system_user": frappe.session.user}, "name")
		if employee:
			conditions.append(f"(mm.assigned_technician = '{employee}' OR mm.owner = '{frappe.session.user}')")
		else:
			conditions.append(f"mm.owner = '{frappe.session.user}'")
	
	if conditions:
		return "AND " + " AND ".join(conditions)
	return ""


def get_row_color(row):
	"""Get row color based on status"""
	if row.get("is_overdue") or (row.get("status") != "Completed" and row.get("status") != "Closed" and 
		row.get("maintenance_date") and getdate(row.get("maintenance_date")) < getdate(today())):
		return "red"
	elif row.get("status") == "Scheduled":
		return "yellow"
	elif row.get("status") == "Completed":
		return "green"
	return None

