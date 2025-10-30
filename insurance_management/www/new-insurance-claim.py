import frappe
from frappe import _

def get_context(context):
    """Portal page for creating new insurance claim"""
    
    context.no_cache = 1
    
    # Check if user is logged in
    if frappe.session.user == "Guest":
        frappe.throw(_("Please login to submit a claim"), frappe.PermissionError)
    
    # Get customer linked to current user
    customer = frappe.db.get_value("Customer", {"email_id": frappe.session.user}, "name")
    
    if not customer:
        frappe.throw(_("No customer account found for your email"), frappe.PermissionError)
    
    context.customer = customer
    context.customer_name = frappe.db.get_value("Customer", customer, "customer_name")
    
    # Get granted insurance applications for this customer
    context.granted_applications = frappe.get_all(
        "Insurance Application",
        filters={
            "applicant": customer,
            "current_stage": "Granted",
            "status": "Closed"
        },
        fields=["name", "insurance_type", "policy_amount", "application_date"]
    )
    
    context.title = _("New Insurance Claim")
    
    return context