# Copyright (c) 2025, Operations and contributors
# Script to create Machine Maintenance Workflow

import frappe

def create_workflow():
	"""Create workflow for Machine Maintenance"""
	
	# Check if workflow already exists
	if frappe.db.exists("Workflow", "Machine Maintenance Workflow"):
		frappe.delete_doc("Workflow", "Machine Maintenance Workflow", force=1)
	
	# Create workflow states first
	states = [
		{"state": "Draft", "doc_status": 0, "update_field": "status", "update_value": "Draft"},
		{"state": "Scheduled", "doc_status": 1, "update_field": "status", "update_value": "Scheduled"},
		{"state": "Completed", "doc_status": 1, "update_field": "status", "update_value": "Completed"},
		{"state": "Closed", "doc_status": 1, "update_field": "status", "update_value": "Closed"}
	]
	
	# Create workflow actions
	actions = [
		{"action_name": "Schedule", "action_link_name": "Schedule"},
		{"action_name": "Mark Completed", "action_link_name": "Mark Completed"},
		{"action_name": "Close", "action_link_name": "Close"}
	]
	
	# Create actions if they don't exist
	for action in actions:
		if not frappe.db.exists("Workflow Action Master", action["action_name"]):
			frappe.get_doc({
				"doctype": "Workflow Action Master",
				"workflow_action_name": action["action_name"]
			}).insert(ignore_permissions=True)
	
	# Create workflow
	workflow = frappe.get_doc({
		"doctype": "Workflow",
		"workflow_name": "Machine Maintenance Workflow",
		"document_type": "Machine Maintenance",
		"is_active": 1,
		"workflow_state_field": "workflow_state",
		"send_email_alert": 1
	})
	
	# Add states
	for state_data in states:
		workflow.append("states", {
			"state": state_data["state"],
			"doc_status": state_data["doc_status"],
			"update_field": state_data["update_field"],
			"update_value": state_data["update_value"],
			"allow_edit": "Technician" if state_data["state"] in ["Draft", "Scheduled"] else "Operations Manager"
		})
	
	# Add transitions
	# Draft -> Scheduled (Technician or Manager)
	workflow.append("transitions", {
		"state": "Draft",
		"action": "Schedule",
		"next_state": "Scheduled",
		"allowed": "Technician"
	})
	
	workflow.append("transitions", {
		"state": "Draft",
		"action": "Schedule",
		"next_state": "Scheduled",
		"allowed": "Operations Manager"
	})
	
	# Scheduled -> Completed (Technician only)
	workflow.append("transitions", {
		"state": "Scheduled",
		"action": "Mark Completed",
		"next_state": "Completed",
		"allowed": "Technician"
	})
	
	# Completed -> Closed (Manager only)
	workflow.append("transitions", {
		"state": "Completed",
		"action": "Close",
		"next_state": "Closed",
		"allowed": "Operations Manager",
		"send_email_alert": 1
	})
	
	workflow.insert(ignore_permissions=True)
	frappe.db.commit()
	
	frappe.msgprint("Workflow created successfully!")
	
	# Create email template for closed notification
	create_email_template()

def create_email_template():
	"""Create email template for workflow notification"""
	if frappe.db.exists("Email Template", "Maintenance Task Closed"):
		return
	
	email_template = frappe.get_doc({
		"doctype": "Email Template",
		"name": "Maintenance Task Closed",
		"subject": "Maintenance Task {{ doc.name }} has been Closed",
		"response": """
		<p>Dear {{ doc.assigned_technician }},</p>
		
		<p>Your maintenance task <strong>{{ doc.name }}</strong> for machine <strong>{{ doc.machine }}</strong> has been closed.</p>
		
		<p><strong>Details:</strong></p>
		<ul>
			<li>Maintenance Date: {{ doc.maintenance_date }}</li>
			<li>Completion Date: {{ doc.completion_date }}</li>
			<li>Total Cost: {{ doc.total_cost }}</li>
		</ul>
		
		<p>Thank you for your work!</p>
		"""
	})
	email_template.insert(ignore_permissions=True)
	frappe.db.commit()

if __name__ == "__main__":
	create_workflow()

