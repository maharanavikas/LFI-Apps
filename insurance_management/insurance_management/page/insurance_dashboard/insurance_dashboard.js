frappe.pages['insurance_dashboard'].on_page_load = function(wrapper) {
    var page = frappe.ui.make_app_page({
        parent: wrapper,
        title: 'Insurance Dashboard',
        single_column: true
    });

    page.main.html('<div id="dashboard-content"></div>');
    
    load_dashboard_data(page);
    
    // Refresh button
    page.set_secondary_action('Refresh', function() {
        load_dashboard_data(page);
    }, 'octicon octicon-sync');
}

function load_dashboard_data(page) {
    frappe.call({
        method: 'insurance_management.api.get_dashboard_data',
        callback: function(r) {
            if (r.message) {
                render_dashboard(page, r.message);
            }
        }
    });
}

function render_dashboard(page, data) {
    const html = `
        <div class="container-fluid mt-4">
            <!-- Summary Cards -->
            <div class="row mb-4">
                <div class="col-md-3">
                    <div class="card text-white bg-primary">
                        <div class="card-body">
                            <h5 class="card-title">Total Applications</h5>
                            <h2>${data.total_applications}</h2>
                        </div>
                    </div>
                </div>
                <div class="col-md-3">
                    <div class="card text-white bg-success">
                        <div class="card-body">
                            <h5 class="card-title">Granted Applications</h5>
                            <h2>${data.granted_applications}</h2>
                        </div>
                    </div>
                </div>
                <div class="col-md-3">
                    <div class="card text-white bg-warning">
                        <div class="card-body">
                            <h5 class="card-title">Pending Applications</h5>
                            <h2>${data.pending_applications}</h2>
                        </div>
                    </div>
                </div>
                <div class="col-md-3">
                    <div class="card text-white bg-info">
                        <div class="card-body">
                            <h5 class="card-title">Total Claims</h5>
                            <h2>${data.total_claims}</h2>
                        </div>
                    </div>
                </div>
            </div>
            
            <!-- Stage Distribution -->
            <div class="row mb-4">
                <div class="col-md-6">
                    <div class="card">
                        <div class="card-header">
                            <h5>Applications by Stage</h5>
                        </div>
                        <div class="card-body">
                            <table class="table table-striped">
                                <thead>
                                    <tr>
                                        <th>Stage</th>
                                        <th>Count</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    ${Object.keys(data.applications_by_stage).map(stage => `
                                        <tr>
                                            <td>${stage}</td>
                                            <td><span class="badge bg-primary">${data.applications_by_stage[stage]}</span></td>
                                        </tr>
                                    `).join('')}
                                </tbody>
                            </table>
                        </div>
                    </div>
                </div>
                
                <div class="col-md-6">
                    <div class="card">
                        <div class="card-header">
                            <h5>Claims by Stage</h5>
                        </div>
                        <div class="card-body">
                            <table class="table table-striped">
                                <thead>
                                    <tr>
                                        <th>Stage</th>
                                        <th>Count</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    ${Object.keys(data.claims_by_stage).map(stage => `
                                        <tr>
                                            <td>${stage}</td>
                                            <td><span class="badge bg-info">${data.claims_by_stage[stage]}</span></td>
                                        </tr>
                                    `).join('')}
                                </tbody>
                            </table>
                        </div>
                    </div>
                </div>
            </div>
            
            <!-- Insurance Types -->
            <div class="row mb-4">
                <div class="col-md-6">
                    <div class="card">
                        <div class="card-header">
                            <h5>Applications by Insurance Type</h5>
                        </div>
                        <div class="card-body">
                            <table class="table table-striped">
                                <thead>
                                    <tr>
                                        <th>Type</th>
                                        <th>Count</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    ${Object.keys(data.applications_by_type).map(type => `
                                        <tr>
                                            <td>${type}</td>
                                            <td><span class="badge bg-secondary">${data.applications_by_type[type]}</span></td>
                                        </tr>
                                    `).join('')}
                                </tbody>
                            </table>
                        </div>
                    </div>
                </div>
                
                <div class="col-md-6">
                    <div class="card">
                        <div class="card-header">
                            <h5>Recent Activity</h5>
                        </div>
                        <div class="card-body">
                            <div class="list-group">
                                ${data.recent_activity.map(activity => `
                                    <div class="list-group-item">
                                        <div class="d-flex w-100 justify-content-between">
                                            <h6 class="mb-1">${activity.name}</h6>
                                            <small>${frappe.datetime.prettyDate(activity.modified)}</small>
                                        </div>
                                        <p class="mb-1">${activity.applicant_name || activity.claimant_name}</p>
                                        <small>Stage: ${activity.current_stage}</small>
                                    </div>
                                `).join('')}
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    `;
    
    page.main.find('#dashboard-content').html(html);
}