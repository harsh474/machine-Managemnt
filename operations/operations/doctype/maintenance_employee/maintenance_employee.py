# Copyright (c) 2025, Operations and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import now_datetime


class MaintenanceEmployee(Document):
	def validate(self):
		# Validate that user_role is selected
		if not self.user_role:
			frappe.throw("User Role is required")
		
		# Ensure the role exists in the system
		if not frappe.db.exists("Role", self.user_role):
			frappe.throw(f"Role '{self.user_role}' does not exist. Please run the setup script to create roles first.")
		
		# Password is required for new employees (when creating system user)
		if self.is_new() and not self.password:
			frappe.throw("Password is required to create system user")
		
		# Track password changes for existing users
		if not self.is_new() and self.has_value_changed("password") and self.password:
			self._password_changed = True
	
	def on_update(self):
		# Update user role if user_role field changed
		if self.system_user:
			user = frappe.get_doc("User", self.system_user)
			current_roles = [d.role for d in user.roles]
			
			# Remove old roles (Technician and Operations Manager)
			if "Technician" in current_roles:
				user.remove_roles("Technician")
			if "Operations Manager" in current_roles:
				user.remove_roles("Operations Manager")
			
			# Add new role from user_role field
			if self.user_role and self.user_role not in current_roles:
				user.append("roles", {
					"role": self.user_role
				})
			
			# Update email if changed
			if user.email != self.email:
				user.email = self.email
			
			# Update password if changed (only if password field has value)
			if hasattr(self, '_password_changed') and self._password_changed and self.password:
				user.new_password = self.password
				self._password_changed = False
			
			user.save(ignore_permissions=True)
			frappe.db.commit()
	
	def on_insert(self):
		# Create system user when employee is created
		if not self.system_user:
			self.create_system_user()
	
	def create_system_user(self):
		"""Create a Frappe User for this employee"""
		# Check if user with this email already exists
		if frappe.db.exists("User", self.email):
			frappe.throw(f"User with email {self.email} already exists")
		
		# Validate user_role is set
		if not self.user_role:
			frappe.throw("User Role must be selected before creating system user")
		
		# Ensure the role exists
		if not frappe.db.exists("Role", self.user_role):
			frappe.throw(f"Role '{self.user_role}' does not exist. Please create it first using the setup script.")
		
		# Create new user
		user = frappe.get_doc({
			"doctype": "User",
			"email": self.email,
			"first_name": self.employee_name.split()[0] if self.employee_name else "",
			"last_name": " ".join(self.employee_name.split()[1:]) if len(self.employee_name.split()) > 1 else "",
			"user_type": "System User",
			"send_welcome_email": 0
		})
		
		# Add role from user_role field
		user.append("roles", {
			"role": self.user_role
		})
		
		user.insert(ignore_permissions=True)
		
		# Set password from password field
		if self.password:
			user.new_password = self.password
			user.save(ignore_permissions=True)
		else:
			frappe.throw("Password is required to create system user")
		
		# Link user back to employee
		self.system_user = user.name
		
		frappe.db.commit()
		frappe.msgprint(f"System user {user.name} created successfully with role '{self.user_role}'")
	
	def on_trash(self):
		# Optionally disable the user instead of deleting
		if self.system_user:
			user = frappe.get_doc("User", self.system_user)
			user.enabled = 0
			user.save(ignore_permissions=True)
			frappe.db.commit()

