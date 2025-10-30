# Copyright (c) 2024, Your Company and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import today
from frappe import _

class InsuranceClaim(Document):
    def validate(self):
        self.validate_insurance_application()
        self.validate_claim_amount()
        self.set_claimant_details()
        
    def validate_insurance_application(self):
        """Validate that insurance application is granted"""
        if self.insurance_application:
            app = frappe.get_doc("Insurance Application", self.insurance_application)
            if app.current_stage != "Granted":
                frappe.throw(_("Claims can only be made against Granted insurance applications"))
                
            # Validate claimant matches applicant
            if app.applicant != self.claimant:
                frappe.throw(_("Claimant must be the same as the insurance applicant"))
                
    def validate_claim_amount(self):
        """Validate claim amount doesn't exceed policy amount"""
        if self.claim_amount and self.policy_amount:
            if self.claim_amount > self.policy_amount:
                frappe.throw(_("Claim amount cannot exceed policy amount"))
                
    def set_claimant_details(self):
        """Fetch claimant details from Customer"""
        if self.claimant and not self.claimant_name:
            customer = frappe.get_doc("Customer", self.claimant)
            self.claimant_name = customer.customer_name
            if hasattr(customer, 'email_id'):
                self.email = customer.email_id
                
    def on_update(self):
        """Trigger on document update"""
        self.send_stage_notification()
        self.update_status_based_on_stage()
        
    def update_status_based_on_stage(self):
        """Update status based on current stage"""
        if self.current_stage in ["Granted", "Closed", "Rejected"]:
            self.claim_status = "Closed"
            if self.current_stage == "Granted" and not self.granted_date:
                self.granted_date = today()
                self.granted_by = frappe.session.user
        else:
            self.claim_status = "Open"
            
    def send_stage_notification(self):
        """Send email notification on stage change"""
        if self.has_value_changed("current_stage"):
            # Notify claimant
            if self.email:
                self.send_email_to_claimant()
            
            # Notify next stage approvers
            self.notify_approvers()
            
    def send_email_to_claimant(self):
        """Send email to claimant about stage change"""
        subject = f"Insurance Claim {self.name} - Status Update"
        message = f"""
        <p>Dear {self.claimant_name},</p>
        <p>Your insurance claim <strong>{self.name}</strong> has been updated.</p>
        <p><strong>Current Stage:</strong> {self.current_stage}</p>
        <p><strong>Insurance Type:</strong> {self.insurance_type}</p>
        <p><strong>Claim Amount:</strong> {self.claim_amount}</p>
        """
        
        if self.approved_amount:
            message += f"<p><strong>Approved Amount:</strong> {self.approved_amount}</p>"
            
        message += """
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
            subject = f"Action Required: Insurance Claim {self.name}"
            message = f"""
            <p>A new insurance claim requires your approval.</p>
            <p><strong>Claim ID:</strong> {self.name}</p>
            <p><strong>Claimant:</strong> {self.claimant_name}</p>
            <p><strong>Insurance Type:</strong> {self.insurance_type}</p>
            <p><strong>Claim Amount:</strong> {self.claim_amount}</p>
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
        """Move claim to next stage"""
        if not self.can_user_approve():
            frappe.throw(_("You don't have permission to approve this stage"))
            
        stage_sequence = ["Applied", "Verified", "Reviewed", "Granted", "Closed"]
        
        if self.current_stage in stage_sequence:
            current_index = stage_sequence.index(self.current_stage)
            if current_index < len(stage_sequence) - 1:
                self.current_stage = stage_sequence[current_index + 1]
                self.save()
                frappe.msgprint(_("Claim moved to {0}").format(self.current_stage))