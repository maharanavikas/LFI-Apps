import frappe
from frappe import _

def get_context(context):
    """Portal page showing user's insurance claims"""
    
    context.no_cache = 1
    
    if frappe.session.user == "Guest":
        frappe.throw(_("Please login to view your claims"), frappe.PermissionError)
    
    customer = frappe.db.get_value("Customer", {"email_id": frappe.session.user}, "name")
    
    if not customer:
        frappe.throw(_("No customer account found"), frappe.PermissionError)
    
    # Get all claims for this customer
    context.claims = frappe.get_all(
        "Insurance Claim",
        filters={"claimant": customer},
        fields=["name", "insurance_application", "insurance_type", "claim_amount", 
                "approved_amount", "claim_date", "current_stage", "claim_status", "reason"],
        order_by="creation desc"
    )
    
    context.title = _("My Insurance Claims")
    
    return context