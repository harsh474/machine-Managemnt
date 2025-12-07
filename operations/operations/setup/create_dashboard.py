# Copyright (c) 2025, Operations and contributors
# Script to create Machine Maintenance Dashboard

import frappe
from frappe.utils import today, get_first_day, get_last_day, add_months

def create_dashboard():
	"""Create Machine Maintenance Dashboard"""
	
	# Check if dashboard already exists
	if frappe.db.exists("Dashboard", "Machine Maintenance"):
		frappe.delete_doc("Dashboard", "Machine Maintenance", force=1)
	
	# Create dashboard
	dashboard = frappe.get_doc({
		"doctype": "Dashboard",
		"dashboard_name": "Machine Maintenance",
		"is_standard": 1
	})
	
	# Create Number Cards (KPIs)
	create_number_cards(dashboard)
	
	# Create Charts
	create_charts(dashboard)
	
	dashboard.insert(ignore_permissions=True)
	frappe.db.commit()
	
	frappe.msgprint("Dashboard created successfully!")


def create_number_cards(dashboard):
	"""Create KPI number cards"""
	
	# 1. Total Completed Tasks
	completed_card = frappe.get_doc({
		"doctype": "Number Card",
		"document_type": "Machine Maintenance",
		"label": "Total Completed Tasks",
		"function": "Count",
		"aggregate_function_based_on": "status",
		"filters_json": '[["Machine Maintenance","status","=","Completed"]]',
		"is_public": 1,
		"is_standard": 1
	})
	completed_card.insert(ignore_permissions=True)
	
	dashboard.append("charts", {
		"chart": completed_card.name,
		"width": "Half"
	})
	
	# 2. Total Overdue Tasks
	overdue_card = frappe.get_doc({
		"doctype": "Number Card",
		"document_type": "Machine Maintenance",
		"label": "Total Overdue Tasks",
		"function": "Count",
		"aggregate_function_based_on": "is_overdue",
		"filters_json": '[["Machine Maintenance","is_overdue","=",1],["Machine Maintenance","status","not in",["Completed","Closed"]]]',
		"is_public": 1,
		"is_standard": 1
	})
	overdue_card.insert(ignore_permissions=True)
	
	dashboard.append("charts", {
		"chart": overdue_card.name,
		"width": "Half"
	})
	
	# 3. Total Maintenance Cost (Current Month)
	first_day = get_first_day(today())
	last_day = get_last_day(today())
	
	cost_card = frappe.get_doc({
		"doctype": "Number Card",
		"document_type": "Machine Maintenance",
		"label": "Total Maintenance Cost (Current Month)",
		"function": "Sum",
		"aggregate_function_based_on": "total_cost",
		"filters_json": f'[["Machine Maintenance","maintenance_date","between",["{first_day}","{last_day}"]]]',
		"is_public": 1,
		"is_standard": 1
	})
	cost_card.insert(ignore_permissions=True)
	
	dashboard.append("charts", {
		"chart": cost_card.name,
		"width": "Half"
	})


def create_charts(dashboard):
	"""Create charts for dashboard"""
	
	# 1. Status Distribution (Pie Chart)
	status_chart = frappe.get_doc({
		"doctype": "Dashboard Chart",
		"chart_name": "Maintenance Status Distribution",
		"chart_type": "Pie",
		"document_type": "Machine Maintenance",
		"group_by_type": "Count",
		"group_by_based_on": "status",
		"filters_json": '[["Machine Maintenance","docstatus","=",1]]',
		"is_public": 1,
		"is_standard": 1
	})
	status_chart.insert(ignore_permissions=True)
	
	dashboard.append("charts", {
		"chart": status_chart.name,
		"width": "Half"
	})
	
	# 2. Monthly Maintenance Cost Trend (Line Chart)
	# Get last 12 months
	months = []
	for i in range(11, -1, -1):
		month_date = add_months(today(), -i)
		months.append(get_first_day(month_date).strftime("%Y-%m-%d"))
	
	cost_trend_chart = frappe.get_doc({
		"doctype": "Dashboard Chart",
		"chart_name": "Monthly Maintenance Cost Trend",
		"chart_type": "Line",
		"document_type": "Machine Maintenance",
		"group_by_type": "Sum",
		"group_by_based_on": "total_cost",
		"time_interval": "Monthly",
		"based_on": "maintenance_date",
		"filters_json": '[["Machine Maintenance","docstatus","=",1]]',
		"timespan": "Last Year",
		"is_public": 1,
		"is_standard": 1
	})
	cost_trend_chart.insert(ignore_permissions=True)
	
	dashboard.append("charts", {
		"chart": cost_trend_chart.name,
		"width": "Full"
	})


if __name__ == "__main__":
	create_dashboard()

