// Copyright (c) 2024, Your Company and contributors
// For license information, please see license.txt

frappe.ui.form.on('Insurance Claim', {
    refresh: function(frm) {
        // Set color indicators based on stage
        set_stage_indicator(frm);
        
        // Add custom buttons
        if (!frm.is_new()) {
            add_action_buttons(frm);
        }
        
        // Filter to show only granted insurance applications
        frm.set_query('insurance_application', function() {
            return {
                filters: {
                    'current_stage': 'Granted',
                    'status': 'Closed'
                }
            };
        });
        
        // If customer portal, auto-fill claimant
        if (frappe.session.user !== 'Administrator' && frappe.user_roles.includes('Customer')) {
            frappe.call({
                method: 'frappe.client.get_value',
                args: {
                    doctype: 'Customer',
                    filters: { 'email_id': frappe.session.user },
                    fieldname: 'name'
                },
                callback: function(r) {
                    if (r.message && r.message.name) {
                        frm.set_value('claimant', r.message.name);
                    }
                }
            });
        }
    },
    
    insurance_application: function(frm) {
        // Auto-populate fields from insurance application
        if (frm.doc.insurance_application) {
            frappe.call({
                method: 'frappe.client.get',
                args: {
                    doctype: 'Insurance Application',
                    name: frm.doc.insurance_application
                },
                callback: function(r) {
                    if (r.message) {
                        frm.set_value('claimant', r.message.applicant);
                        frm.set_value('insurance_type', r.message.insurance_type);
                        frm.set_value('policy_amount', r.message.policy_amount);
                        
                        // Copy approval stages from application
                        if (r.message.approval_stages && r.message.approval_stages.length > 0) {
                            frm.clear_table('approval_stages');
                            r.message.approval_stages.forEach(function(stage) {
                                let row = frm.add_child('approval_stages');
                                row.stage_name = map_stage_name(stage.stage_name);
                                row.approver = stage.approver;
                            });
                            frm.refresh_field('approval_stages');
                        }
                    }
                }
            });
        }
    },
    
    claim_amount: function(frm) {
        // Warn if claim amount exceeds policy amount
        if (frm.doc.claim_amount && frm.doc.policy_amount) {
            if (frm.doc.claim_amount > frm.doc.policy_amount) {
                frappe.msgprint({
                    title: __('Warning'),
                    indicator: 'orange',
                    message: __('Claim amount exceeds policy amount')
                });
            }
        }
    }
});

function set_stage_indicator(frm) {
    const stage_colors = {
        'Applied': 'blue',
        'Verified': 'orange',
        'Reviewed': 'purple',
        'Granted': 'green',
        'Closed': 'gray',
        'Rejected': 'red'
    };
    
    if (frm.doc.current_stage) {
        frm.page.set_indicator(frm.doc.current_stage, stage_colors[frm.doc.current_stage] || 'gray');
    }
}

function add_action_buttons(frm) {
    // Only show buttons for open claims
    if (frm.doc.claim_status === 'Open' && frm.doc.current_stage !== 'Rejected') {
        
        // Approve/Move to Next Stage button
        if (frm.doc.current_stage !== 'Closed') {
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
        
        // Set Approved Amount button (for Granted stage)
        if (frm.doc.current_stage === 'Reviewed') {
            frm.add_custom_button(__('Set Approved Amount'), function() {
                frappe.prompt([
                    {
                        fieldname: 'approved_amount',
                        fieldtype: 'Currency',
                        label: __('Approved Amount'),
                        reqd: 1,
                        default: frm.doc.claim_amount
                    }
                ], function(values) {
                    frm.set_value('approved_amount', values.approved_amount);
                    frm.save();
                }, __('Set Approved Amount'), __('Set'));
            });
        }
        
        // Reject button
        frm.add_custom_button(__('Reject Claim'), function() {
            frappe.prompt([
                {
                    fieldname: 'reason',
                    fieldtype: 'Small Text',
                    label: __('Rejection Reason'),
                    reqd: 1
                }
            ], function(values) {
                frappe.call({
                    method: 'reject_claim',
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
            }, __('Reject Claim'), __('Reject'));
        }).addClass('btn-danger');
    }
}

function map_stage_name(app_stage) {
    // Map application stages to claim stages
    const stage_map = {
        'Applied': 'Applied',
        'Reviewed': 'Verified',
        'Approved': 'Reviewed',
        'Granted': 'Granted'
    };
    return stage_map[app_stage] || 'Verified';
}