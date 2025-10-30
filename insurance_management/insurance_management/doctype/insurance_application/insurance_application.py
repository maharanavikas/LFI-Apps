# Copyright (c) 2024, Your Company and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import add_years, today, nowdate
from frappe import _

class InsuranceApplication(Document):
    def validate(self):
        self.validate_dates()
        self.calculate_end_date()
        self.set_applicant_details()
        
    def validate_dates(self):
        """Validate date fields"""
        if self.start_date and self.application_date:
            if self.start_date < self.application_date:
                frappe.throw(_("Start Date cannot be before Application Date"))
                
    def calculate_end_date(self):
        """Calculate end date based on start date and duration"""
        if self.start_date and self.duration:
            self.end_date = add_years(self.start_date, self.duration)
            
    def set_applicant_details(self):
        """Fetch applicant details from Customer"""
        if self.applicant and not self.applicant_name:
            customer = frappe.get_doc("Customer", self.applicant)
            self.applicant_name = customer.customer_name
            if hasattr(customer, 'email_id'):
                self.email = customer.email_id
                
    def before_submit(self):
        """Validation before submission"""
        if self.current_stage != "Granted":
            frappe.throw(_("Application can only be submitted when Granted"))
            
    def on_update(self):
        """Trigger on document update"""
        self.send_stage_notification()
        self.update_status_based_on_stage()
        
    def update_status_based_on_stage(self):
        """Update status based on current stage"""
        if self.current_stage == "Granted":
            self.status = "Closed"
            if not self.granted_date:
                self.granted_date = today()
                self.granted_by = frappe.session.user
        elif self.current_stage == "Rejected":
            self.status = "Closed"
        else:
            self.status = "Open"
            
    def send_stage_notification(self):
        """Send email notification on stage change"""
        if self.has_value_changed("current_stage"):
            # Notify applicant
            if self.email:
                self.send_email_to_applicant()
            
            # Notify next stage approvers
            self.notify_approvers()
            
    def send_email_to_applicant(self):
        """Send email to applicant about stage change"""
        subject = f"Insurance Application {self.name} - Status Update"
        message = f"""
        <p>Dear {self.applicant_name},</p>
        <p>Your insurance application <strong>{self.name}</strong> has been updated.</p>
        <p><strong>Current Stage:</strong> {self.current_stage}</p>
        <p><strong>Insurance Type:</strong> {self.insurance_type}</p>
        <p><strong>Policy Amount:</strong> {self.policy_amount}</p>
        <p>Please log in to the portal to view more details.</p>
        <p>Thank you!</p>
        """
        
        try:
            frappe.sendmail(
                recipients=[self.email],
                subject=subject,
                message=message,
                reference_doctype=self.doctype,
                reference_name=self.name
            )
        except Exception as e:
            frappe.log_error(f"Failed to send email: {str(e)}")
            
    def notify_approvers(self):
        """Notify approvers for current stage"""
        approvers = self.get_approvers_for_stage(self.current_stage)
        
        if approvers:
            subject = f"Action Required: Insurance Application {self.name}"
            message = f"""
            <p>A new insurance application requires your approval.</p>
            <p><strong>Application ID:</strong> {self.name}</p>
            <p><strong>Applicant:</strong> {self.applicant_name}</p>
            <p><strong>Insurance Type:</strong> {self.insurance_type}</p>
            <p><strong>Policy Amount:</strong> {self.policy_amount}</p>
            <p><strong>Current Stage:</strong> {self.current_stage}</p>
            <p>Please review and take action.</p>
            """
            
            try:
                frappe.sendmail(
                    recipients=approvers,
                    subject=subject,
                    message=message,
                    reference_doctype=self.doctype,
                    reference_name=self.name
                )
            except Exception as e:
                frappe.log_error(f"Failed to send email to approvers: {str(e)}")
                
    def get_approvers_for_stage(self, stage):
        """Get list of approvers for a specific stage"""
        approvers = []
        for row in self.approval_stages:
            if row.stage_name == stage and row.approver:
                approvers.append(row.approver)
        return approvers
        
    @frappe.whitelist()
    def move_to_next_stage(self):
        """Move application to next stage"""
        if not self.can_user_approve():
            frappe.throw(_("You don't have permission to approve this stage"))
            
        stage_sequence = ["Applied", "Reviewed", "Approved", "Granted"]
        
        if self.current_stage in stage_sequence:
            current_index = stage_sequence.index(self.current_stage)
            if current_index < len(stage_sequence) - 1:
                self.current_stage = stage_sequence[current_index + 1]
                self.save()
                frappe.msgprint(_("Application moved to {0}").format(self.current_stage))
            else:
                frappe.msgprint(_("Application is already at final stage"))
        else:
            frappe.throw(_("Cannot move from current stage"))
            
    @frappe.whitelist()
    def reject_application(self, reason):
        """Reject the application"""
        if not self.can_user_approve():
            frappe.throw(_("You don't have permission to reject this application"))
            
        self.current_stage = "Rejected"
        self.rejection_reason = reason
        self.status = "Closed"
        self.save()
        frappe.msgprint(_("Application has been rejected"))
        
    def can_user_approve(self):
        """Check if current user can approve current stage"""
        current_user = frappe.session.user
        
        # System Manager can always approve
        if "System Manager" in frappe.get_roles():
            return True
            
        # Check if user is in approval list for current stage
        approvers = self.get_approvers_for_stage(self.current_stage)
        return current_user in approvers