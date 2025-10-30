import frappe
from frappe import _

@frappe.whitelist()
def get_dashboard_data():
    """Get dashboard statistics"""
    
    data = {}
    
    # Total applications
    data['total_applications'] = frappe.db.count('Insurance Application')
    
    # Granted applications
    data['granted_applications'] = frappe.db.count('Insurance Application', {
        'current_stage': 'Granted'
    })
    
    # Pending applications
    data['pending_applications'] = frappe.db.count('Insurance Application', {
        'status': 'Open'
    })
    
    # Total claims
    data['total_claims'] = frappe.db.count('Insurance Claim')
    
    # Applications by stage
    data['applications_by_stage'] = {}
    stages = frappe.get_all('Insurance Application', 
                           fields=['current_stage', 'count(*) as count'],
                           group_by='current_stage')
    for stage in stages:
        data['applications_by_stage'][stage.current_stage] = stage.count
    
    # Claims by stage
    data['claims_by_stage'] = {}
    claim_stages = frappe.get_all('Insurance Claim',
                                  fields=['current_stage', 'count(*) as count'],
                                  group_by='current_stage')
    for stage in claim_stages:
        data['claims_by_stage'][stage.current_stage] = stage.count
    
    # Applications by type
    data['applications_by_type'] = {}
    types = frappe.get_all('Insurance Application',
                          fields=['insurance_type', 'count(*) as count'],
                          group_by='insurance_type')
    for type_data in types:
        data['applications_by_type'][type_data.insurance_type] = type_data.count
    
    # Recent activity
    recent_apps = frappe.get_all('Insurance Application',
                                fields=['name', 'applicant_name', 'current_stage', 'modified'],
                                order_by='modified desc',
                                limit=5)
    recent_claims = frappe.get_all('Insurance Claim',
                                  fields=['name', 'claimant_name', 'current_stage', 'modified'],
                                  order_by='modified desc',
                                  limit=5)
    
    data['recent_activity'] = sorted(recent_apps + recent_claims, 
                                    key=lambda x: x.modified, 
                                    reverse=True)[:10]
    
    return data