# Copyright (c) 2025, Operations and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import today, getdate, nowdate


class MachineMaintenance(Document):
	def validate(self):
		# Check if overdue
		if self.maintenance_date and getdate(self.maintenance_date) < getdate(today()):
			if self.status not in ["Completed", "Closed"]:
				self.is_overdue = 1
			else:
				self.is_overdue = 0
		else:
			self.is_overdue = 0
		
		# Calculate total cost from parts
		self.calculate_total_cost()
	
	def calculate_total_cost(self):
		"""Calculate total cost from maintenance parts"""
		total = 0
		if self.maintenance_parts:
			for part in self.maintenance_parts:
				if part.quantity and part.rate:
					part.amount = part.quantity * part.rate
					total += part.amount
		self.total_cost = total
	
	def before_save(self):
		# Recalculate total cost
		self.calculate_total_cost()
	
	def on_submit(self):
		# Validate technician assignment
		if not self.assigned_technician:
			frappe.throw("Technician must be assigned before submission")
		
		# Set status to Scheduled if currently Draft
		if self.status == "Draft":
			self.status = "Scheduled"
		
		# Update machine's last maintenance date if completed
		if self.status == "Completed" and self.completion_date:
			machine = frappe.get_doc("Machine", self.machine)
			machine.last_maintenance_date = self.completion_date
			machine.save(ignore_permissions=True)
	
	def on_update_after_submit(self):
		# Set completion date when status changes to Completed
		if self.status == "Completed" and not self.completion_date:
			self.completion_date = today()
			self.db_set("completion_date", self.completion_date)
		
		# Update machine's last maintenance date when completed
		if self.status == "Completed" and self.completion_date:
			machine = frappe.get_doc("Machine", self.machine)
			machine.last_maintenance_date = self.completion_date
			machine.save(ignore_permissions=True)
	
	def on_cancel(self):
		# Reset status to Draft on cancel
		self.status = "Draft"
		self.db_set("status", "Draft")


@frappe.whitelist()
def get_permission_query_conditions(user):
	"""Filter records for Technicians - they can only see their own tasks"""
	if "Technician" in frappe.get_roles(user):
		# Get employee record for this user
		employee = frappe.db.get_value("Maintenance Employee", {"system_user": user}, "name")
		if employee:
			return f"""(`tabMachine Maintenance`.assigned_technician = '{employee}' OR `tabMachine Maintenance`.owner = '{user}')"""
		else:
			# If no employee record, only show records they created
			return f"""(`tabMachine Maintenance`.owner = '{user}')"""
	return ""


def has_permission(doc, user, ptype="read"):
	"""Check if user has permission to access this document"""
	if "Operations Manager" in frappe.get_roles(user) or "System Manager" in frappe.get_roles(user):
		return True
	
	if "Technician" in frappe.get_roles(user):
		# Get employee record for this user
		employee = frappe.db.get_value("Maintenance Employee", {"system_user": user}, "name")
		if employee:
			# Technicians can access if they are assigned or they created it
			return doc.assigned_technician == employee or doc.owner == user
		else:
			# If no employee record, only if they created it
			return doc.owner == user
	
	return False

