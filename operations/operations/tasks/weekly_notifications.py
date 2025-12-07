# Copyright (c) 2025, Operations and contributors
# Weekly notification for overdue maintenance tasks

import frappe
from frappe import _
from frappe.utils import today, getdate, get_datetime


def send_weekly_overdue_notifications():
	"""Send weekly email notifications to technicians about overdue tasks"""
	
	# Get all overdue maintenance tasks
	overdue_tasks = frappe.db.sql("""
		SELECT 
			mm.name,
			mm.maintenance_date,
			mm.machine,
			mm.assigned_technician,
			mm.description,
			mm.status,
			me.employee_name,
			me.email,
			m.machine_name
		FROM `tabMachine Maintenance` mm
		INNER JOIN `tabMaintenance Employee` me ON mm.assigned_technician = me.name
		INNER JOIN `tabMachine` m ON mm.machine = m.name
		WHERE mm.docstatus = 1
			AND mm.status IN ('Draft', 'Scheduled')
			AND mm.maintenance_date < %s
			AND mm.is_overdue = 1
			AND me.email IS NOT NULL
			AND me.is_active = 1
		ORDER BY mm.assigned_technician, mm.maintenance_date
	""", (today(),), as_dict=1)
	
	if not overdue_tasks:
		return
	
	# Group tasks by technician
	tasks_by_technician = {}
	for task in overdue_tasks:
		technician_email = task.email
		if technician_email not in tasks_by_technician:
			tasks_by_technician[technician_email] = {
				"technician_name": task.employee_name,
				"tasks": []
			}
		tasks_by_technician[technician_email]["tasks"].append(task)
	
	# Send email to each technician
	for email, data in tasks_by_technician.items():
		send_notification_email(email, data["technician_name"], data["tasks"])


def send_notification_email(email, technician_name, tasks):
	"""Send email notification to a technician"""
	
	# Build email content
	subject = _("Weekly Overdue Maintenance Tasks Reminder")
	
	message = f"""
	<p>Dear {technician_name},</p>
	
	<p>This is a weekly reminder about your overdue maintenance tasks. Please find the list below:</p>
	
	<table border="1" cellpadding="5" cellspacing="0" style="border-collapse: collapse; width: 100%;">
		<thead>
			<tr style="background-color: #f0f0f0;">
				<th>Task ID</th>
				<th>Machine</th>
				<th>Maintenance Date</th>
				<th>Status</th>
				<th>Description</th>
			</tr>
		</thead>
		<tbody>
	"""
	
	for task in tasks:
		message += f"""
			<tr>
				<td><a href="/app/machine-maintenance/{task.name}">{task.name}</a></td>
				<td>{task.machine_name}</td>
				<td>{task.maintenance_date}</td>
				<td>{task.status}</td>
				<td>{task.description or '-'}</td>
			</tr>
		"""
	
	message += """
		</tbody>
	</table>
	
	<p>Please complete these tasks at your earliest convenience.</p>
	
	<p>Thank you!</p>
	"""
	
	# Send email
	frappe.sendmail(
		recipients=[email],
		subject=subject,
		message=message
	)
	
	frappe.logger().info(f"Sent overdue tasks notification to {email}")

