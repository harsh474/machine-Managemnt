# Copyright (c) 2025, Operations and contributors
# Master setup script to initialize all components

import frappe

def setup_all():
	"""Setup all components of Machine Maintenance System"""
	
	frappe.msgprint("Starting Machine Maintenance System setup...")
	
	# 1. Create Roles
	create_roles()
	
	# 2. Create Workflow
	from operations.operations.setup.create_workflow import create_workflow
	create_workflow()
	
	# 3. Create Report
	from operations.operations.setup.create_report import create_report
	create_report()
	
	# 4. Create Dashboard
	from operations.operations.setup.create_dashboard import create_dashboard
	create_dashboard()
	
	frappe.msgprint("Machine Maintenance System setup completed successfully!")
	frappe.db.commit()


def create_roles():
	"""Create Technician and Operations Manager roles if they don't exist"""
	
	roles = ["Technician", "Operations Manager"]
	
	for role_name in roles:
		if not frappe.db.exists("Role", role_name):
			role = frappe.get_doc({
				"doctype": "Role",
				"role_name": role_name,
				"desk_access": 1
			})
			role.insert(ignore_permissions=True)
			frappe.msgprint(f"Created role: {role_name}")
		else:
			frappe.msgprint(f"Role {role_name} already exists")


if __name__ == "__main__":
	setup_all()

