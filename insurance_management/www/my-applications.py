import frappe
from frappe import _

def get_context(context):
    """Portal page showing user's insurance applications"""
    
    context.no_cache = 1
    
    if frappe.session.user == "Guest":
        frappe.throw(_("Please login to view your applications"), frappe.PermissionError)
    
    customer = frappe.db.get_value("Customer", {"email_id": frappe.session.user}, "name")
    
    if not customer:
        frappe.throw(_("No customer account found"), frappe.PermissionError)
    
    # Get all applications for this customer
    context.applications = frappe.get_all(
        "Insurance Application",
        filters={"applicant": customer},
        fields=["name", "insurance_type", "policy_amount", "application_date", 
                "current_stage", "status", "duration"],
        order_by="creation desc"
    )
    
    context.title = _("My Insurance Applications")
    
    return context