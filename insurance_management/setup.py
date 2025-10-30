import frappe
from frappe import _

def after_install():
    """Run after app installation"""
    create_custom_roles()
    setup_portal_menu()
    create_sample_data()
    
def create_custom_roles():
    """Create custom roles if they don't exist"""
    roles = ['Insurance Manager', 'Insurance Staff']
    
    for role_name in roles:
        if not frappe.db.exists('Role', role_name):
            role = frappe.get_doc({
                'doctype': 'Role',
                'role_name': role_name,
                'desk_access': 1
            })
            role.insert(ignore_permissions=True)
            frappe.db.commit()
            
    frappe.msgprint(_("Custom roles created successfully"))

def setup_portal_menu():
    """Setup portal menu items"""
    portal_items = [
        {
            'title': 'My Applications',
            'enabled': 1,
            'route': '/my-applications',
            'reference_doctype': 'Insurance Application'
        },
        {
            'title': 'My Claims',
            'enabled': 1,
            'route': '/my-claims',
            'reference_doctype': 'Insurance Claim'
        }
    ]
    
    for item in portal_items:
        if not frappe.db.exists('Portal Menu Item', {'route': item['route']}):
            doc = frappe.get_doc({
                'doctype': 'Portal Menu Item',
                **item
            })
            doc.insert(ignore_permissions=True)
            
    frappe.db.commit()

def create_sample_data():
    """Create sample approval stages"""
    # This can be expanded to create sample workflows
    pass