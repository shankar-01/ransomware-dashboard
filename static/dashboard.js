// Dashboard JavaScript for interactive charts and data fetching

let refreshInterval = 3600; // Default 1 hour
let refreshTimer = null;

// Initialize dashboard
document.addEventListener('DOMContentLoaded', function() {
    setupEventListeners();
    loadFilterOptions().then(() => {
        // Initialize period selector with default (month view)
        updatePeriodSelector();
        // Initialize countries period selector
        updateCountriesPeriodSelector();
        // Load default data (current month)
        loadVictimsOverTime();
        // Load all other data (countries will use default period)
        loadAllData();
    });
    startAutoRefresh();
});

// Setup event listeners
function setupEventListeners() {
    // Refresh interval input
    document.getElementById('refresh-interval').addEventListener('change', function(e) {
        refreshInterval = parseInt(e.target.value) || 3600;
        if (refreshInterval < 60) refreshInterval = 60;
        startAutoRefresh();
    });

    // View type selector - only update period selector, don't load data
    document.getElementById('victims-time-view-type').addEventListener('change', function() {
        updatePeriodSelector();
    });
    
    // Apply Filter button
    document.getElementById('apply-victims-filter-btn').addEventListener('click', loadVictimsOverTime);
    
    // Countries view type selector
    document.getElementById('countries-view-type').addEventListener('change', function() {
        updateCountriesPeriodSelector();
    });
    
    // Apply Countries Filter button
    document.getElementById('apply-countries-filter-btn').addEventListener('click', function() {
        loadCountriesChart();
        loadWorldMap();
    });
}

// Load filter options
async function loadFilterOptions() {
    try {
        const response = await fetch('/api/filter-options');
        const data = await response.json();
        
        // Populate group filters
        populateSelect('victims-time-group-filter', data.groups);
        
        // Populate sector filters
        populateSelect('victims-time-sector-filter', data.sectors);
        
        // Populate country filters
        populateSelect('victims-time-country-filter', data.countries);
    } catch (error) {
        console.error('Error loading filter options:', error);
    }
}

function populateSelect(selectId, options) {
    const select = document.getElementById(selectId);
    options.forEach(option => {
        if (option.value) {
            const optionElement = document.createElement('option');
            optionElement.value = option.value;
            optionElement.textContent = option.label;
            select.appendChild(optionElement);
        }
    });
}

// Load all data
async function loadAllData() {
    await Promise.all([
        loadKPIs(),
        loadCountriesChart(),
        loadWorldMap(),
        loadGroupsChart(),
        loadSectorsChart(),
        loadRecentPosts()
    ]);
}

// Load KPIs
async function loadKPIs() {
    try {
        const response = await fetch('/api/kpis');
        const data = await response.json();
        
        document.getElementById('kpi-recent-victims').innerHTML = `
            <div class="kpi-value">${data.recent_victims}</div>
            <div class="kpi-label">New Victims (24h)</div>
        `;
        
        document.getElementById('kpi-total-groups').innerHTML = `
            <div class="kpi-value">${data.total_groups}</div>
            <div class="kpi-label">Active Groups</div>
        `;
        
        document.getElementById('kpi-total-sectors').innerHTML = `
            <div class="kpi-value">${data.total_sectors}</div>
            <div class="kpi-label">Targeted Sectors</div>
        `;
        
        document.getElementById('last-updated').textContent = data.last_updated;
    } catch (error) {
        console.error('Error loading KPIs:', error);
    }
}

// Update period selector based on view type
function updatePeriodSelector() {
    const viewType = document.getElementById('victims-time-view-type').value;
    const periodSelect = document.getElementById('victims-time-period-select');
    const periodLabel = document.getElementById('victims-time-period-label');
    
    periodSelect.innerHTML = '<option value="">Select...</option>';
    
    const today = new Date();
    const currentYear = today.getFullYear();
    const currentMonth = today.getMonth() + 1; // 1-12
    
    if (viewType === 'year') {
        periodLabel.textContent = 'Select Year:';
        // Show years from current year going back 10 years
        for (let year = currentYear; year >= currentYear - 10; year--) {
            const option = document.createElement('option');
            option.value = year;
            option.textContent = year;
            if (year === currentYear) option.selected = true;
            periodSelect.appendChild(option);
        }
    } else if (viewType === 'month') {
        periodLabel.textContent = 'Select Month:';
        const monthNames = [
            'January', 'February', 'March', 'April', 'May', 'June',
            'July', 'August', 'September', 'October', 'November', 'December'
        ];
        // Show months from current month going back 12 months
        for (let i = 0; i < 12; i++) {
            let month = currentMonth - i;
            let year = currentYear;
            
            if (month <= 0) {
                month += 12;
                year -= 1;
            }
            
            const option = document.createElement('option');
            option.value = `${year}-${String(month).padStart(2, '0')}`;
            option.textContent = `${monthNames[month - 1]} ${year}`;
            if (i === 0) option.selected = true;
            periodSelect.appendChild(option);
        }
    }
}

// Update countries period selector based on view type
function updateCountriesPeriodSelector() {
    const viewType = document.getElementById('countries-view-type').value;
    const periodSelect = document.getElementById('countries-period-select');
    const periodLabel = document.getElementById('countries-period-label');
    
    periodSelect.innerHTML = '<option value="">Select...</option>';
    
    const today = new Date();
    const currentYear = today.getFullYear();
    const currentMonth = today.getMonth() + 1; // 1-12
    
    if (viewType === 'year') {
        periodLabel.textContent = 'Select Year:';
        // Show years from current year going back 10 years
        for (let year = currentYear; year >= currentYear - 10; year--) {
            const option = document.createElement('option');
            option.value = year;
            option.textContent = year;
            if (year === currentYear) option.selected = true;
            periodSelect.appendChild(option);
        }
    } else if (viewType === 'month') {
        periodLabel.textContent = 'Select Month:';
        const monthNames = [
            'January', 'February', 'March', 'April', 'May', 'June',
            'July', 'August', 'September', 'October', 'November', 'December'
        ];
        // Show months from current month going back 12 months
        for (let i = 0; i < 12; i++) {
            let month = currentMonth - i;
            let year = currentYear;
            
            if (month <= 0) {
                month += 12;
                year -= 1;
            }
            
            const option = document.createElement('option');
            option.value = `${year}-${String(month).padStart(2, '0')}`;
            option.textContent = `${monthNames[month - 1]} ${year}`;
            if (i === 0) option.selected = true;
            periodSelect.appendChild(option);
        }
    }
}

// Show loading indicator
function showChartLoader(chartId, message = 'Loading chart data...') {
    document.getElementById(chartId).innerHTML = `
        <div style="text-align: center; padding: 2rem; color: #666;">
            <div class="loader" style="display: inline-block; width: 40px; height: 40px; border: 4px solid #f3f3f3; border-top: 4px solid #667eea; border-radius: 50%; animation: spin 1s linear infinite;"></div>
            <p style="margin-top: 1rem;">${message}</p>
        </div>
    `;
}

// Load Victims Over Time Chart
async function loadVictimsOverTime() {
    const chartId = 'victims-over-time-chart';
    
    // Show loading indicator
    showChartLoader(chartId, 'Loading victims data...');
    
    try {
        const group = document.getElementById('victims-time-group-filter').value;
        const sector = document.getElementById('victims-time-sector-filter').value;
        const country = document.getElementById('victims-time-country-filter').value;
        const viewType = document.getElementById('victims-time-view-type').value;
        const periodValue = document.getElementById('victims-time-period-select').value;
        
        // If no period selected, use current month as default
        let year = '';
        let month = '';
        
        if (!periodValue) {
            // Default to current month
            const today = new Date();
            year = today.getFullYear();
            month = String(today.getMonth() + 1).padStart(2, '0');
        } else if (viewType === 'year') {
            year = periodValue;
            month = ''; // Don't filter by month when viewing by year
        } else if (viewType === 'month') {
            // periodValue format: "YYYY-MM"
            const [yearPart, monthPart] = periodValue.split('-');
            year = yearPart;
            month = monthPart; // Keep as-is (e.g., "02" or "2")
        }
        
        const params = new URLSearchParams();
        if (group) params.append('group', group);
        if (sector) params.append('sector', sector);
        if (country) params.append('country', country);
        if (year) params.append('year', year);
        if (month) params.append('month', month);
        
        const response = await fetch(`/api/victims-over-time?${params}`);
        const result = await response.json();
        
        if (result.data && result.data.length > 0) {
            // Apply strict client-side filtering by year and month
            let filteredData = result.data;
            
            if (year && month) {
                // Filter to exact year and month
                const targetYear = parseInt(year);
                const targetMonth = parseInt(month);
                
                filteredData = result.data.filter(d => {
                    const date = new Date(d.date);
                    return date.getFullYear() === targetYear && (date.getMonth() + 1) === targetMonth;
                });
            } else if (year && !month) {
                // Filter to exact year only
                const targetYear = parseInt(year);
                filteredData = result.data.filter(d => {
                    const date = new Date(d.date);
                    return date.getFullYear() === targetYear;
                });
            }
            
            if (filteredData.length === 0) {
                document.getElementById(chartId).innerHTML = 
                    '<div style="text-align: center; padding: 2rem; color: #666;">No data available for the selected period</div>';
                return;
            }
            
            const dates = filteredData.map(d => d.date);
            const victims = filteredData.map(d => d.victims);
            
            const trace = {
                x: dates,
                y: victims,
                type: 'scatter',
                mode: 'lines+markers',
                name: 'Victims',
                line: { color: '#667eea', width: 3, shape: 'spline' },
                marker: { size: 6, color: '#667eea' }
            };
            
            const layout = {
                plot_bgcolor: 'white',
                paper_bgcolor: 'white',
                hovermode: 'x unified',
                height: 450,
                margin: { l: 60, r: 50, t: 20, b: 50 },
                xaxis: { showgrid: true, gridcolor: '#e0e0e0' },
                yaxis: { showgrid: true, gridcolor: '#e0e0e0', title: 'Number of Victims' }
            };
            
            // Clear loader before plotting
            document.getElementById(chartId).innerHTML = '';
            Plotly.newPlot(chartId, [trace], layout);
        } else {
            document.getElementById(chartId).innerHTML = 
                '<div style="text-align: center; padding: 2rem; color: #666;">No data available for the selected period</div>';
        }
    } catch (error) {
        console.error('Error loading victims over time:', error);
        document.getElementById(chartId).innerHTML = 
            '<div style="text-align: center; padding: 2rem; color: #d32f2f;">Error loading data. Please try again.</div>';
    }
}

// Load Countries Chart
async function loadCountriesChart() {
    showChartLoader('countries-chart', 'Loading countries data...');
    try {
        const viewType = document.getElementById('countries-view-type').value;
        const periodValue = document.getElementById('countries-period-select').value;
        
        // If no period selected, use current month as default
        let year = '';
        let month = '';
        
        if (!periodValue) {
            // Default to current month
            const today = new Date();
            year = today.getFullYear();
            month = String(today.getMonth() + 1).padStart(2, '0');
        } else if (viewType === 'year') {
            year = periodValue;
            month = ''; // Don't filter by month when viewing by year
        } else if (viewType === 'month') {
            // periodValue format: "YYYY-MM"
            const [yearPart, monthPart] = periodValue.split('-');
            year = yearPart;
            month = monthPart; // Keep as-is (e.g., "02" or "2")
        }
        
        const params = new URLSearchParams();
        if (year) params.append('year', year);
        if (month) params.append('month', month);
        
        const response = await fetch(`/api/countries?${params}`);
        const result = await response.json();
        
        if (result.countries && result.countries.length > 0) {
            const countries = result.countries.slice(0, 15);
            const countryCol = countries[0].hasOwnProperty('country') ? 'country' : 
                              Object.keys(countries[0]).find(k => k.toLowerCase().includes('country'));
            const victimsCol = countries[0].hasOwnProperty('victims') ? 'victims' : 
                              Object.keys(countries[0]).find(k => k.toLowerCase().includes('victim') || k.toLowerCase().includes('count'));
            
            const sorted = countries.sort((a, b) => (b[victimsCol] || 0) - (a[victimsCol] || 0));
            
            const trace = {
                x: sorted.map(c => c[victimsCol] || 0),
                y: sorted.map(c => c[countryCol] || 'Unknown'),
                type: 'bar',
                orientation: 'h',
                marker: { 
                    color: sorted.map(c => c[victimsCol] || 0), 
                    colorscale: 'Reds',
                    showscale: true,
                    colorbar: {
                        title: 'Victims',
                        thickness: 15,
                        len: 0.5
                    },
                    cmin: 0,
                    cmax: Math.max(...sorted.map(c => c[victimsCol] || 0))
                }
            };
            
            const layout = {
                plot_bgcolor: 'white',
                paper_bgcolor: 'white',
                height: 500,
                margin: { l: 120, r: 50, t: 20, b: 50 },
                yaxis: { categoryorder: 'total ascending' },
                xaxis: { showgrid: true, gridcolor: '#e0e0e0', title: 'Number of Victims' }
            };
            
            // Clear loader before plotting
            document.getElementById('countries-chart').innerHTML = '';
            Plotly.newPlot('countries-chart', [trace], layout);
        } else {
            document.getElementById('countries-chart').innerHTML = 
                '<div style="text-align: center; padding: 2rem; color: #666;">No data available</div>';
        }
    } catch (error) {
        console.error('Error loading countries chart:', error);
        document.getElementById('countries-chart').innerHTML = 
            '<div style="text-align: center; padding: 2rem; color: #d32f2f;">Error loading data</div>';
    }
}

// Load World Map
async function loadWorldMap() {
    showChartLoader('world-map-chart', 'Loading world map data...');
    try {
        const viewType = document.getElementById('countries-view-type').value;
        const periodValue = document.getElementById('countries-period-select').value;
        
        // If no period selected, use current month as default
        let year = '';
        let month = '';
        
        if (!periodValue) {
            // Default to current month
            const today = new Date();
            year = today.getFullYear();
            month = String(today.getMonth() + 1).padStart(2, '0');
        } else if (viewType === 'year') {
            year = periodValue;
            month = ''; // Don't filter by month when viewing by year
        } else if (viewType === 'month') {
            // periodValue format: "YYYY-MM"
            const [yearPart, monthPart] = periodValue.split('-');
            year = yearPart;
            month = monthPart; // Keep as-is (e.g., "02" or "2")
        }
        
        const params = new URLSearchParams();
        if (year) params.append('year', year);
        if (month) params.append('month', month);
        
        const response = await fetch(`/api/countries?${params}`);
        const result = await response.json();
        
        if (result.countries && result.countries.length > 0) {
            const countries = result.countries;
            const countryCol = countries[0].hasOwnProperty('country') ? 'country' : 
                              Object.keys(countries[0]).find(k => k.toLowerCase().includes('country'));
            const victimsCol = countries[0].hasOwnProperty('victims') ? 'victims' : 
                              Object.keys(countries[0]).find(k => k.toLowerCase().includes('victim') || k.toLowerCase().includes('count'));
            
            const trace = {
                type: 'choropleth',
                locations: countries.map(c => c[countryCol] || ''),
                z: countries.map(c => c[victimsCol] || 0),
                locationmode: 'country names',
                colorscale: 'Reds',
                marker: { line: { color: 'white', width: 0.5 } },
                colorbar: { 
                    title: 'Number of Victims',
                    thickness: 20,
                    len: 0.6
                },
                zmin: 0,
                zmax: Math.max(...countries.map(c => c[victimsCol] || 0))
            };
            
            const layout = {
                plot_bgcolor: 'white',
                paper_bgcolor: 'white',
                height: 500,
                margin: { l: 0, r: 0, t: 20, b: 0 },
                geo: {
                    showframe: false,
                    showcoastlines: true,
                    projection: { type: 'equirectangular' },
                    bgcolor: 'rgba(0,0,0,0)'
                }
            };
            
            // Clear loader before plotting
            document.getElementById('world-map-chart').innerHTML = '';
            Plotly.newPlot('world-map-chart', [trace], layout);
        } else {
            document.getElementById('world-map-chart').innerHTML = 
                '<div style="text-align: center; padding: 2rem; color: #666;">No data available</div>';
        }
    } catch (error) {
        console.error('Error loading world map:', error);
        document.getElementById('world-map-chart').innerHTML = 
            '<div style="text-align: center; padding: 2rem; color: #d32f2f;">Error loading data</div>';
    }
}

// Load Groups Chart
async function loadGroupsChart() {
    showChartLoader('groups-chart', 'Loading groups data...');
    try {
        const response = await fetch('/api/groups');
        const result = await response.json();
        
        if (result.groups && result.groups.length > 0) {
            const groups = result.groups;
            const nameCol = "group";
            const victimsCol = "victims";
            
            const trace = {
                x: groups.map(g => g[nameCol] || 'Unknown'),
                y: groups.map(g => g[victimsCol] || 0),
                type: 'bar',
                marker: { color: groups.map(g => g[victimsCol] || 0), colorscale: 'Reds' }
            };
            
            const layout = {
                plot_bgcolor: 'white',
                paper_bgcolor: 'white',
                height: 500,
                margin: { l: 50, r: 50, t: 20, b: 120 },
                xaxis: { tickangle: -45, categoryorder: 'total descending', showgrid: true, gridcolor: '#e0e0e0' },
                yaxis: { showgrid: true, gridcolor: '#e0e0e0', title: 'Number of Victims' }
            };
            
            // Clear loader before plotting
            document.getElementById('groups-chart').innerHTML = '';
            Plotly.newPlot('groups-chart', [trace], layout);
        } else {
            document.getElementById('groups-chart').innerHTML = 
                '<div style="text-align: center; padding: 2rem; color: #666;">No data available</div>';
        }
    } catch (error) {
        console.error('Error loading groups chart:', error);
        document.getElementById('groups-chart').innerHTML = 
            '<div style="text-align: center; padding: 2rem; color: #d32f2f;">Error loading data</div>';
    }
}

// Load Sectors Chart
async function loadSectorsChart() {
    showChartLoader('sectors-chart', 'Loading sectors data...');
    try {
        const response = await fetch('/api/sectors');
        const result = await response.json();
        
        if (result.sectors && result.sectors.length > 0) {
            const sectors = result.sectors;
            const sectorCol = sectors[0].hasOwnProperty('sector') ? 'sector' : 
                             Object.keys(sectors[0]).find(k => k.toLowerCase().includes('sector') || k.toLowerCase().includes('industry'));
            const victimsCol = sectors[0].hasOwnProperty('victims') ? 'victims' : 
                              Object.keys(sectors[0]).find(k => k.toLowerCase().includes('victim') || k.toLowerCase().includes('count'));
            
            // Pie chart
            const pieTrace = {
                labels: sectors.map(s => s[sectorCol] || 'Unknown'),
                values: sectors.map(s => s[victimsCol] || 0),
                type: 'pie',
                hole: 0.4,
                domain: { x: [0, 0.48] }
            };
            
            // Bar chart
            const barTrace = {
                x: sectors.map(s => s[sectorCol] || 'Unknown'),
                y: sectors.map(s => s[victimsCol] || 0),
                type: 'bar',
                marker: { color: '#667eea' },
                domain: { x: [0.52, 1] }
            };
            
            const layout = {
                plot_bgcolor: 'white',
                paper_bgcolor: 'white',
                height: 500,
                margin: { l: 50, r: 50, t: 50, b: 100 },
                showlegend: false,
                xaxis: { domain: [0.52, 1], tickangle: -45, showgrid: true, gridcolor: '#e0e0e0' },
                yaxis: { domain: [0, 1], showgrid: true, gridcolor: '#e0e0e0', title: 'Number of Victims' }
            };
            
            // Clear loader before plotting
            document.getElementById('sectors-chart').innerHTML = '';
            Plotly.newPlot('sectors-chart', [pieTrace, barTrace], layout);
        } else {
            document.getElementById('sectors-chart').innerHTML = 
                '<div style="text-align: center; padding: 2rem; color: #666;">No data available</div>';
        }
    } catch (error) {
        console.error('Error loading sectors chart:', error);
        document.getElementById('sectors-chart').innerHTML = 
            '<div style="text-align: center; padding: 2rem; color: #d32f2f;">Error loading data</div>';
    }
}

// Load Recent Posts Table
async function loadRecentPosts() {
    try {
        
        const response = await fetch(`/api/recent-posts`);
        const result = await response.json();
        
        if (result.posts && result.posts.length > 0) {
            let tableHTML = `
                <table style="width: 100%; border-collapse: collapse; margin-top: 1rem;">
                    <thead>
                        <tr style="background-color: #667eea; color: white;">
                            <th style="padding: 12px; text-align: left; border: 1px solid #667eea;">Date</th>
                            <th style="padding: 12px; text-align: left; border: 1px solid #667eea;">Victim</th>
                            <th style="padding: 12px; text-align: left; border: 1px solid #667eea;">Country</th>
                            <th style="padding: 12px; text-align: left; border: 1px solid #667eea;">Ransomware Group</th>
                            <th style="padding: 12px; text-align: left; border: 1px solid #667eea;">Title</th>
                        </tr>
                    </thead>
                    <tbody>
            `;
            
            result.posts.forEach((post, index) => {
                const bgColor = index % 2 === 0 ? 'white' : '#f8f9fa';
                // Escape HTML to prevent XSS
                const escapeHtml = (text) => {
                    const div = document.createElement('div');
                    div.textContent = text;
                    return div.innerHTML;
                };
                
                tableHTML += `
                    <tr style="background-color: ${bgColor};">
                        <td style="padding: 12px; border: 1px solid #e0e0e0;">${escapeHtml(post.Date || 'N/A')}</td>
                        <td style="padding: 12px; border: 1px solid #e0e0e0;">${escapeHtml(post.Victim || 'N/A')}</td>
                        <td style="padding: 12px; border: 1px solid #e0e0e0;">${escapeHtml(post.Country || 'N/A')}</td>
                        <td style="padding: 12px; border: 1px solid #e0e0e0;">${escapeHtml(post['Ransomware Group'] || 'N/A')}</td>
                        <td style="padding: 12px; border: 1px solid #e0e0e0;">${escapeHtml(post.Title || 'N/A')}</td>
                    </tr>
                `;
            });
            
            tableHTML += '</tbody></table>';
            document.getElementById('recent-posts-table').innerHTML = tableHTML;
        } else {
            document.getElementById('recent-posts-table').innerHTML = 
                '<div style="text-align: center; padding: 2rem; color: #666;">No recent posts available</div>';
        }
    } catch (error) {
        console.error('Error loading recent posts:', error);
        document.getElementById('recent-posts-table').innerHTML = 
            '<div style="text-align: center; padding: 2rem; color: #d32f2f;">Error loading data. Please try again.</div>';
    }
}

// Auto-refresh functionality
function startAutoRefresh() {
    if (refreshTimer) {
        clearInterval(refreshTimer);
    }
    
    refreshTimer = setInterval(() => {
        loadAllData();
    }, refreshInterval * 1000);
}
