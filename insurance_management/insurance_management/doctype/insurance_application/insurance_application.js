// Copyright (c) 2024, Your Company and contributors
// For license information, please see license.txt

frappe.ui.form.on('Insurance Application', {
    refresh: function(frm) {
        // Set color indicators based on stage
        set_stage_indicator(frm);
        
        // Add custom buttons
        if (!frm.is_new()) {
            add_action_buttons(frm);
        }
        
        // Filter customer to only show customers
        frm.set_query('applicant', function() {
            return {
                filters: {
                    'disabled': 0
                }
            };
        });
        
        // Add dashboard info
        if (frm.doc.name) {
            add_dashboard_info(frm);
        }
    },
    
    insurance_type: function(frm) {
        // Set default durations based on insurance type
        if (frm.doc.insurance_type && !frm.doc.duration) {
            const default_durations = {
                'Health': 1,
                'Vehicle': 1,
                'Property': 5,
                'Life': 20,
                'Travel': 1,
                'Business': 3
            };
            frm.set_value('duration', default_durations[frm.doc.insurance_type] || 1);
        }
    },
    
    start_date: function(frm) {
        // Calculate end date when start date changes
        if (frm.doc.start_date && frm.doc.duration) {
            frappe.call({
                method: 'frappe.utils.add_years',
                args: {
                    date: frm.doc.start_date,
                    years: frm.doc.duration
                },
                callback: function(r) {
                    if (r.message) {
                        frm.set_value('end_date', r.message);
                    }
                }
            });
        }
    },
    
    duration: function(frm) {
        // Recalculate end date when duration changes
        if (frm.doc.start_date && frm.doc.duration) {
            frappe.call({
                method: 'frappe.utils.add_years',
                args: {
                    date: frm.doc.start_date,
                    years: frm.doc.duration
                },
                callback: function(r) {
                    if (r.message) {
                        frm.set_value('end_date', r.message);
                    }
                }
            });
        }
    }
});

function set_stage_indicator(frm) {
    const stage_colors = {
        'Applied': 'blue',
        'Reviewed': 'orange',
        'Approved': 'purple',
        'Granted': 'green',
        'Rejected': 'red'
    };
    
    if (frm.doc.current_stage) {
        frm.page.set_indicator(frm.doc.current_stage, stage_colors[frm.doc.current_stage] || 'gray');
    }
}

function add_action_buttons(frm) {
    // Only show buttons for open applications
    if (frm.doc.status === 'Open' && frm.doc.current_stage !== 'Rejected') {
        
        // Approve/Move to Next Stage button
        if (frm.doc.current_stage !== 'Granted') {
            frm.add_custom_button(__('Approve & Move to Next Stage'), function() {
                frappe.call({
                    method: 'move_to_next_stage',
                    doc: frm.doc,
                    callback: function(r) {
                        if (!r.exc) {
                            frm.reload_doc();
                        }
                    }
                });
            }).addClass('btn-primary');
        }
        
        // Reject button
        frm.add_custom_button(__('Reject Application'), function() {
            frappe.prompt([
                {
                    fieldname: 'reason',
                    fieldtype: 'Small Text',
                    label: __('Rejection Reason'),
                    reqd: 1
                }
            ], function(values) {
                frappe.call({
                    method: 'reject_application',
                    doc: frm.doc,
                    args: {
                        reason: values.reason
                    },
                    callback: function(r) {
                        if (!r.exc) {
                            frm.reload_doc();
                        }
                    }
                });
            }, __('Reject Application'), __('Reject'));
        }).addClass('btn-danger');
    }
    
    // View related claims button
    if (frm.doc.current_stage === 'Granted') {
        frm.add_custom_button(__('View Claims'), function() {
            frappe.set_route('List', 'Insurance Claim', {
                'insurance_application': frm.doc.name
            });
        });
    }
}

function add_dashboard_info(frm) {
    if (frm.doc.current_stage === 'Granted') {
        // Show related claims count
        frappe.call({
            method: 'frappe.client.get_count',
            args: {
                doctype: 'Insurance Claim',
                filters: {
                    'insurance_application': frm.doc.name
                }
            },
            callback: function(r) {
                if (r.message) {
                    frm.dashboard.add_indicator(__('Total Claims: {0}', [r.message]), 'blue');
                }
            }
        });
    }
}

// Child table: Approval Stage Users
frappe.ui.form.on('Approval Stage User', {
    stage_name: function(frm, cdt, cdn) {
        // Can add validation or auto-population logic here
    }
});