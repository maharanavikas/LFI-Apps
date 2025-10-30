import frappe
from frappe import _

def get_context(context):
    """Portal page for creating new insurance application"""
    
    context.no_cache = 1
    
    # Check if user is logged in
    if frappe.session.user == "Guest":
        frappe.throw(_("Please login to submit an application"), frappe.PermissionError)
    
    # Get customer linked to current user
    customer = frappe.db.get_value("Customer", {"email_id": frappe.session.user}, "name")
    
    if not customer:
        frappe.throw(_("No customer account found for your email"), frappe.PermissionError)
    
    context.customer = customer
    context.customer_name = frappe.db.get_value("Customer", customer, "customer_name")
    
    # Get insurance types
    context.insurance_types = ["Health", "Vehicle", "Property", "Life", "Travel", "Business"]
    
    context.title = _("New Insurance Application")
    
    return context