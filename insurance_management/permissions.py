import frappe
from frappe import _

def has_website_permission_insurance_application(doc, ptype, user, verbose=False):
    """Check if user has permission to view insurance application"""
    if user == "Guest":
        return False
    
    # Get customer linked to user
    customer = frappe.db.get_value("Customer", {"email_id": user}, "name")
    
    if not customer:
        return False
    
    # User can only view their own applications
    if doc.applicant == customer:
        return True
    
    return False

def has_website_permission_insurance_claim(doc, ptype, user, verbose=False):
    """Check if user has permission to view insurance claim"""
    if user == "Guest":
        return False
    
    # Get customer linked to user
    customer = frappe.db.get_value("Customer", {"email_id": user}, "name")
    
    if not customer:
        return False
    
    # User can only view their own claims
    if doc.claimant == customer:
        return True
    
    return False

def get_permission_query_conditions_insurance_application(user):
    """Permission query for Insurance Application list"""
    if not user:
        user = frappe.session.user
    
    # System Manager and Insurance Manager can see all
    if "System Manager" in frappe.get_roles(user) or "Insurance Manager" in frappe.get_roles(user):
        return ""
    
    # Insurance Staff can see all but with limited edit rights
    if "Insurance Staff" in frappe.get_roles(user):
        return ""
    
    # Customers can only see their own
    customer = frappe.db.get_value("Customer", {"email_id": user}, "name")
    if customer:
        return f"`tabInsurance Application`.applicant = '{customer}'"
    
    return "1=0"  # No access by default

def get_permission_query_conditions_insurance_claim(user):
    """Permission query for Insurance Claim list"""
    if not user:
        user = frappe.session.user
    
    # System Manager and Insurance Manager can see all
    if "System Manager" in frappe.get_roles(user) or "Insurance Manager" in frappe.get_roles(user):
        return ""
    
    # Insurance Staff can see all but with limited edit rights
    if "Insurance Staff" in frappe.get_roles(user):
        return ""
    
    # Customers can only see their own
    customer = frappe.db.get_value("Customer", {"email_id": user}, "name")
    if customer:
        return f"`tabInsurance Claim`.claimant = '{customer}'"
    
    return "1=0"  # No access by default

def has_permission_insurance_application(doc, ptype, user):
    """Check if user has permission on Insurance Application"""
    if "System Manager" in frappe.get_roles(user):
        return True
    
    if "Insurance Manager" in frappe.get_roles(user):
        return True
    
    # Check if user is assigned approver for current stage
    for row in doc.approval_stages:
        if row.approver == user and row.stage_name == doc.current_stage:
            return True
    
    # Customers can view their own
    customer = frappe.db.get_value("Customer", {"email_id": user}, "name")
    if customer and doc.applicant == customer:
        return True
    
    return False

def has_permission_insurance_claim(doc, ptype, user):
    """Check if user has permission on Insurance Claim"""
    if "System Manager" in frappe.get_roles(user):
        return True
    
    if "Insurance Manager" in frappe.get_roles(user):
        return True
    
    # Check if user is assigned approver for current stage
    for row in doc.approval_stages:
        if row.approver == user and row.stage_name == doc.current_stage:
            return True
    
    # Customers can view their own
    customer = frappe.db.get_value("Customer", {"email_id": user}, "name")
    if customer and doc.claimant == customer:
        return True
    
    return False