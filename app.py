import dash
from dash import dcc, html, Input, Output, dash_table
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
from datetime import datetime, timedelta
import api_call

# Initialize the Dash app
# Dash automatically loads CSS files from the 'assets' folder
app = dash.Dash(__name__)
app.title = "Ransomware Threat Intelligence Dashboard"

# Custom HTML template with Google Fonts
# CSS is loaded from assets/style.css automatically
app.index_string = '''
<!DOCTYPE html>
<html>
    <head>
        {%metas%}
        <title>{%title%}</title>
        {%favicon%}
        {%css%}
        <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    </head>
    <body>
        {%app_entry%}
        <footer>
            {%config%}
            {%scripts%}
            {%renderer%}
        </footer>
    </body>
</html>
'''

# Define the app layout
app.layout = html.Div([
    # Header
    html.Div([
        html.H1("🛡️ Ransomware Threat Intelligence Dashboard"),
        html.P("Real-time monitoring of global ransomware victims and attacks")
    ], className="header"),
    
    # Main container
    html.Div([
        # Common Controls (Top Level)
        html.Div([
            html.Div([
                html.Label("Auto-Refresh Interval (seconds):", className="control-label"),
                dcc.Input(
                    id="refresh-interval",
                    type="number",
                    value=300,
                    min=60,
                    step=60,
                    style={
                        "width": "100%",
                        "padding": "0.75rem",
                        "border": "2px solid #e0e0e0",
                        "borderRadius": "8px",
                        "fontSize": "1rem"
                    }
                )
            ], style={"width": "30%", "display": "inline-block", "marginRight": "3%"}),
            
            html.Div([
                html.Label("Last Updated:", className="control-label"),
                html.Div(id="last-updated", style={
                    "padding": "0.75rem",
                    "background": "#f8f9fa",
                    "borderRadius": "8px",
                    "fontSize": "1rem",
                    "color": "#495057"
                })
            ], style={"width": "30%", "display": "inline-block", "marginRight": "3%"}),
            
            html.Div([
                html.Label("Status:", className="control-label"),
                html.Div(id="api-status", style={
                    "padding": "0.75rem",
                    "background": "#d4edda",
                    "borderRadius": "8px",
                    "fontSize": "1rem",
                    "color": "#155724",
                    "fontWeight": "600"
                }, children="🟢 Connected")
            ], style={"width": "30%", "display": "inline-block"}),
        ], className="common-controls"),
        
        # KPI Cards Row
        html.Div([
            html.Div([
                html.Div(id="kpi-recent-victims", className="kpi-card")
            ], style={"width": "24%", "display": "inline-block", "marginRight": "1.33%"}),
            
            html.Div([
                html.Div(id="kpi-total-groups", className="kpi-card")
            ], style={"width": "24%", "display": "inline-block", "marginRight": "1.33%"}),
            
            html.Div([
                html.Div(id="kpi-total-countries", className="kpi-card")
            ], style={"width": "24%", "display": "inline-block", "marginRight": "1.33%"}),
            
            html.Div([
                html.Div(id="kpi-total-sectors", className="kpi-card")
            ], style={"width": "24%", "display": "inline-block"}),
        ], style={"padding": "0 1.5rem", "marginBottom": "1.5rem"}),
        
        # Chart 1: Total Victims Over Time (with its own filters)
        html.Div([
            html.Div([
                html.Div("Total Victims Over Time", className="chart-title"),
                
                # Component-specific filters
                html.Div([
                    html.Div("Filters for this chart:", className="filter-title"),
                    html.Div([
                        html.Div([
                            html.Label("Group:", style={"fontSize": "0.85rem", "fontWeight": "500", "marginBottom": "0.3rem"}),
                            dcc.Dropdown(
                                id="victims-time-group-filter",
                                placeholder="All Groups",
                                clearable=True,
                                style={"width": "100%"}
                            )
                        ], style={"width": "19%", "display": "inline-block", "marginRight": "1%"}),
                        
                        html.Div([
                            html.Label("Sector:", style={"fontSize": "0.85rem", "fontWeight": "500", "marginBottom": "0.3rem"}),
                            dcc.Dropdown(
                                id="victims-time-sector-filter",
                                placeholder="All Sectors",
                                clearable=True,
                                style={"width": "100%"}
                            )
                        ], style={"width": "19%", "display": "inline-block", "marginRight": "1%"}),
                        
                        html.Div([
                            html.Label("Country:", style={"fontSize": "0.85rem", "fontWeight": "500", "marginBottom": "0.3rem"}),
                            dcc.Dropdown(
                                id="victims-time-country-filter",
                                placeholder="All Countries",
                                clearable=True,
                                style={"width": "100%"}
                            )
                        ], style={"width": "19%", "display": "inline-block", "marginRight": "1%"}),
                        
                        html.Div([
                            html.Label("Year:", style={"fontSize": "0.85rem", "fontWeight": "500", "marginBottom": "0.3rem"}),
                            dcc.Input(
                                id="victims-time-year-filter",
                                type="number",
                                placeholder="All Years",
                                style={"width": "100%", "padding": "0.5rem", "border": "1px solid #ddd", "borderRadius": "5px"}
                            )
                        ], style={"width": "19%", "display": "inline-block", "marginRight": "1%"}),
                        
                        html.Div([
                            html.Label("Month:", style={"fontSize": "0.85rem", "fontWeight": "500", "marginBottom": "0.3rem"}),
                            dcc.Input(
                                id="victims-time-month-filter",
                                type="number",
                                placeholder="All Months",
                                min=1,
                                max=12,
                                style={"width": "100%", "padding": "0.5rem", "border": "1px solid #ddd", "borderRadius": "5px"}
                            )
                        ], style={"width": "19%", "display": "inline-block"}),
                    ])
                ], className="filter-section"),
                
                dcc.Graph(id="victims-over-time-chart")
            ], className="chart-container", style={"width": "100%"}),
        ], style={"padding": "0 1.5rem", "marginBottom": "1.5rem"}),
        
        # Charts Row 2: Countries (no filters needed - shows all)
        html.Div([
            html.Div([
                html.Div("Most Targeted Countries", className="chart-title"),
                dcc.Graph(id="countries-chart")
            ], className="chart-container", style={"width": "49%", "display": "inline-block", "marginRight": "2%"}),
            
            html.Div([
                html.Div("Geographic Distribution", className="chart-title"),
                dcc.Graph(id="world-map-chart")
            ], className="chart-container", style={"width": "49%", "display": "inline-block"}),
        ], style={"padding": "0 1.5rem", "marginBottom": "1.5rem"}),
        
        # Charts Row 3: Groups and Sectors (no filters needed)
        html.Div([
            html.Div([
                html.Div("Ransomware Groups by Victim Count", className="chart-title"),
                dcc.Graph(id="groups-chart")
            ], className="chart-container", style={"width": "49%", "display": "inline-block", "marginRight": "2%"}),
            
            html.Div([
                html.Div("Victims by Industry Sector", className="chart-title"),
                dcc.Graph(id="sectors-chart")
            ], className="chart-container", style={"width": "49%", "display": "inline-block"}),
        ], style={"padding": "0 1.5rem", "marginBottom": "1.5rem"}),
        
        # Recent Posts Table (with filters)
        html.Div([
            html.Div([
                html.Div("Recent Dark Web Leak Posts", className="chart-title"),
                
                # Component-specific filters for posts table
                html.Div([
                    html.Div("Filters for this table:", className="filter-title"),
                    html.Div([
                        html.Div([
                            html.Label("Group:", style={"fontSize": "0.85rem", "fontWeight": "500", "marginBottom": "0.3rem"}),
                            dcc.Dropdown(
                                id="posts-group-filter",
                                placeholder="All Groups",
                                clearable=True,
                                style={"width": "100%"}
                            )
                        ], style={"width": "32%", "display": "inline-block", "marginRight": "2%"}),
                        
                        html.Div([
                            html.Label("Sector:", style={"fontSize": "0.85rem", "fontWeight": "500", "marginBottom": "0.3rem"}),
                            dcc.Dropdown(
                                id="posts-sector-filter",
                                placeholder="All Sectors",
                                clearable=True,
                                style={"width": "100%"}
                            )
                        ], style={"width": "32%", "display": "inline-block", "marginRight": "2%"}),
                        
                        html.Div([
                            html.Label("Country:", style={"fontSize": "0.85rem", "fontWeight": "500", "marginBottom": "0.3rem"}),
                            dcc.Dropdown(
                                id="posts-country-filter",
                                placeholder="All Countries",
                                clearable=True,
                                style={"width": "100%"}
                            )
                        ], style={"width": "32%", "display": "inline-block"}),
                    ])
                ], className="filter-section"),
                
                html.Div(id="recent-posts-table")
            ], className="chart-container", style={"width": "100%"}),
        ], style={"padding": "0 1.5rem", "marginBottom": "1.5rem"}),
        
        # Auto-refresh interval
        dcc.Interval(
            id='interval-component',
            interval=300*1000,  # 5 minutes in milliseconds
            n_intervals=0
        ),
        
        # Store for data
        dcc.Store(id='data-store')
        
    ], style={"maxWidth": "1600px", "margin": "0 auto", "padding": "1rem 0"}),
])

# Callback to update data store
@app.callback(
    Output('data-store', 'data'),
    [Input('interval-component', 'n_intervals'),
     Input('victims-time-group-filter', 'value'),
     Input('victims-time-sector-filter', 'value'),
     Input('victims-time-country-filter', 'value'),
     Input('victims-time-year-filter', 'value'),
     Input('victims-time-month-filter', 'value')]
)
def update_data_store(n, group, sector, country, year, month):
    try:
        # Convert year and month to strings if they exist
        year_str = str(year) if year else ""
        month_str = str(month) if month else ""
        
        data = {
            'recent_victims': api_call.recent_victims(),
            'groups': api_call.list_groups_with_victims_count(),
            'countries': api_call.list_countries_with_victims_count(),
            'sectors': api_call.list_industry_with_victims_count(),
            'recent_posts': api_call.recent_cyber_attacks_posts(),
            'victims_over_time': api_call.victims_over_time(
                group=group or "",
                sector=sector or "",
                country=country or "",
                year=year_str,
                month=month_str
            )
        }
        
        # Debug: Print data structure
        print(f"\n=== Data Store Update ===")
        print(f"Recent victims count: {len(data.get('recent_victims', []))}")
        print(f"Groups count: {len(data.get('groups', []))}")
        print(f"Countries count: {len(data.get('countries', []))}")
        print(f"Sectors count: {len(data.get('sectors', []))}")
        print(f"Recent posts count: {len(data.get('recent_posts', []))}")
        
        if isinstance(data.get('victims_over_time'), dict):
            victims_ot = data['victims_over_time'].get('victims', [])
            print(f"Victims over time count: {len(victims_ot)}")
            if victims_ot:
                print(f"Sample victim keys: {list(victims_ot[0].keys()) if isinstance(victims_ot, list) else 'N/A'}")
        
        return data
    except Exception as e:
        print(f"Error updating data: {e}")
        import traceback
        traceback.print_exc()
        return {}

# Callback to update last updated time
@app.callback(
    Output('last-updated', 'children'),
    Input('data-store', 'data')
)
def update_last_updated(data):
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

# Callback to update filter options for victims over time
@app.callback(
    [Output('victims-time-group-filter', 'options'),
     Output('victims-time-sector-filter', 'options'),
     Output('victims-time-country-filter', 'options')],
    Input('data-store', 'data')
)
def update_victims_time_filters(data):
    if not data:
        return [], [], []
    
    group_options = [{'label': g.get('name', 'Unknown'), 'value': g.get('name', '')} 
                     for g in data.get('groups', [])]
    sector_options = [{'label': s.get('sector', 'Unknown'), 'value': s.get('sector', '')} 
                     for s in data.get('sectors', [])]
    country_options = [{'label': c.get('country', 'Unknown'), 'value': c.get('country', '')} 
                       for c in data.get('countries', [])]
    
    return group_options, sector_options, country_options

# Callback to update filter options for posts table
@app.callback(
    [Output('posts-group-filter', 'options'),
     Output('posts-sector-filter', 'options'),
     Output('posts-country-filter', 'options')],
    Input('data-store', 'data')
)
def update_posts_filters(data):
    if not data:
        return [], [], []
    
    group_options = [{'label': g.get('name', 'Unknown'), 'value': g.get('name', '')} 
                     for g in data.get('groups', [])]
    sector_options = [{'label': s.get('sector', 'Unknown'), 'value': s.get('sector', '')} 
                     for s in data.get('sectors', [])]
    country_options = [{'label': c.get('country', 'Unknown'), 'value': c.get('country', '')} 
                       for c in data.get('countries', [])]
    
    return group_options, sector_options, country_options

# Callback for KPI cards
@app.callback(
    [Output('kpi-recent-victims', 'children'),
     Output('kpi-total-groups', 'children'),
     Output('kpi-total-countries', 'children'),
     Output('kpi-total-sectors', 'children')],
    Input('data-store', 'data')
)
def update_kpis(data):
    if not data:
        return [html.Div([
            html.Div("...", className="kpi-value"),
            html.Div("Loading...", className="kpi-label")
        ])] * 4
    
    recent_count = len(data.get('recent_victims', []))
    groups_count = len(data.get('groups', []))
    countries_count = len(data.get('countries', []))
    sectors_count = len(data.get('sectors', []))
    
    return [
        html.Div([
            html.Div(str(recent_count), className="kpi-value"),
            html.Div("New Victims (24h)", className="kpi-label")
        ]),
        html.Div([
            html.Div(str(groups_count), className="kpi-value"),
            html.Div("Active Groups", className="kpi-label")
        ]),
        html.Div([
            html.Div(str(countries_count), className="kpi-value"),
            html.Div("Affected Countries", className="kpi-label")
        ]),
        html.Div([
            html.Div(str(sectors_count), className="kpi-value"),
            html.Div("Targeted Sectors", className="kpi-label")
        ])
    ]

# Callback for victims over time chart
@app.callback(
    Output('victims-over-time-chart', 'figure'),
    Input('data-store', 'data')
)
def update_victims_over_time(data):
    if not data or 'victims_over_time' not in data:
        fig = go.Figure()
        fig.add_annotation(
            text="No data available. Please check filters or wait for data to load.",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False,
            font=dict(size=16, color="#666")
        )
        fig.update_layout(plot_bgcolor='white', paper_bgcolor='white', height=400)
        return fig
    
    victims_data = data['victims_over_time']
    
    # Process the data - handle different response structures
    if isinstance(victims_data, dict):
        if 'victims' in victims_data:
            victims = victims_data['victims']
        elif 'result' in victims_data:
            victims = victims_data['result']
        else:
            victims = []
    elif isinstance(victims_data, list):
        victims = victims_data
    else:
        victims = []
    
    if not victims:
        fig = go.Figure()
        fig.add_annotation(
            text="No victims data found. Try adjusting filters.",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False,
            font=dict(size=16, color="#666")
        )
        fig.update_layout(plot_bgcolor='white', paper_bgcolor='white', height=400)
        return fig
    
    # Convert to DataFrame
    df = pd.DataFrame(victims)
    print(f"\n=== Victims Over Time Debug ===")
    print(f"DataFrame shape: {df.shape}")
    print(f"Columns: {df.columns.tolist()}")
    if not df.empty:
        print(f"Sample row: {df.iloc[0].to_dict()}")
    
    # Try to find date column
    date_col = None
    for col in df.columns:
        col_lower = col.lower()
        if 'date' in col_lower or 'published' in col_lower or 'time' in col_lower or 'created' in col_lower:
            date_col = col
            break
    
    if date_col:
        df['date'] = pd.to_datetime(df[date_col], errors='coerce')
        df = df.dropna(subset=['date'])
        if not df.empty:
            df = df.sort_values('date')
            daily_counts = df.groupby(df['date'].dt.date).size().reset_index(name='count')
            daily_counts.columns = ['date', 'victims']
            
            fig = px.line(
                daily_counts,
                x='date',
                y='victims',
                title="",
                labels={'date': 'Date', 'victims': 'Number of Victims'},
                color_discrete_sequence=['#667eea'],
                line_shape='spline'
            )
            fig.update_traces(line=dict(width=3), marker=dict(size=6))
        else:
            fig = go.Figure()
            fig.add_annotation(text="No valid dates found in data", showarrow=False)
    else:
        # Fallback: show total count
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=[datetime.now().date()],
            y=[len(victims)],
            mode='markers+lines',
            name='Total Victims',
            line=dict(color='#667eea', width=3),
            marker=dict(size=10, color='#667eea')
        ))
        fig.add_annotation(
            text=f"Total Victims: {len(victims)}<br>(Date column not found in data)",
            xref="paper", yref="paper",
            x=0.5, y=0.3, showarrow=False,
            font=dict(size=12, color="#666")
        )
    
    fig.update_layout(
        plot_bgcolor='white',
        paper_bgcolor='white',
        hovermode='x unified',
        height=450,
        margin=dict(l=60, r=50, t=20, b=50),
        xaxis=dict(showgrid=True, gridcolor='#e0e0e0'),
        yaxis=dict(showgrid=True, gridcolor='#e0e0e0', title="Number of Victims")
    )
    return fig

# Callback for countries chart
@app.callback(
    Output('countries-chart', 'figure'),
    Input('data-store', 'data')
)
def update_countries_chart(data):
    if not data or 'countries' not in data:
        fig = go.Figure()
        fig.add_annotation(text="No data available", showarrow=False)
        fig.update_layout(plot_bgcolor='white', paper_bgcolor='white', height=500)
        return fig
    
    countries = data['countries']
    
    if not countries:
        fig = go.Figure()
        fig.add_annotation(text="No countries data available", showarrow=False)
        fig.update_layout(plot_bgcolor='white', paper_bgcolor='white', height=500)
        return fig
    
    df = pd.DataFrame(countries)
    print(f"\n=== Countries Chart Debug ===")
    print(f"Columns: {df.columns.tolist()}")
    if not df.empty:
        print(f"Sample row: {df.iloc[0].to_dict()}")
    
    # Check if required columns exist
    country_col = None
    victims_col = None
    
    for col in df.columns:
        col_lower = col.lower()
        if 'country' in col_lower:
            country_col = col
        if 'victim' in col_lower or 'count' in col_lower:
            victims_col = col
    
    if not country_col or not victims_col:
        fig = go.Figure()
        fig.add_annotation(
            text=f"Invalid data structure. Columns found: {df.columns.tolist()}",
            showarrow=False
        )
        fig.update_layout(plot_bgcolor='white', paper_bgcolor='white', height=500)
        return fig
    
    # Ensure numeric values
    df[victims_col] = pd.to_numeric(df[victims_col], errors='coerce').fillna(0)
    df = df[df[victims_col] > 0].sort_values(victims_col, ascending=False).head(15)
    
    if df.empty:
        fig = go.Figure()
        fig.add_annotation(text="No data available", showarrow=False)
        fig.update_layout(plot_bgcolor='white', paper_bgcolor='white', height=500)
        return fig
    
    fig = px.bar(
        df,
        x=victims_col,
        y=country_col,
        orientation='h',
        title="",
        labels={victims_col: 'Number of Victims', country_col: 'Country'},
        color=victims_col,
        color_continuous_scale='Blues'
    )
    
    fig.update_layout(
        plot_bgcolor='white',
        paper_bgcolor='white',
        height=500,
        margin=dict(l=120, r=50, t=20, b=50),
        yaxis={'categoryorder': 'total ascending'},
        showlegend=False,
        xaxis=dict(showgrid=True, gridcolor='#e0e0e0', title="Number of Victims"),
        yaxis_title="Country"
    )
    return fig

# Callback for world map chart
@app.callback(
    Output('world-map-chart', 'figure'),
    Input('data-store', 'data')
)
def update_world_map(data):
    if not data or 'countries' not in data:
        fig = go.Figure()
        fig.add_annotation(text="No data available", showarrow=False)
        fig.update_layout(plot_bgcolor='white', paper_bgcolor='white', height=500)
        return fig
    
    countries = data['countries']
    
    if not countries:
        fig = go.Figure()
        fig.add_annotation(text="No countries data available", showarrow=False)
        fig.update_layout(plot_bgcolor='white', paper_bgcolor='white', height=500)
        return fig
    
    df = pd.DataFrame(countries)
    
    # Find columns
    country_col = None
    victims_col = None
    
    for col in df.columns:
        col_lower = col.lower()
        if 'country' in col_lower:
            country_col = col
        if 'victim' in col_lower or 'count' in col_lower:
            victims_col = col
    
    if not country_col or not victims_col:
        fig = go.Figure()
        fig.add_annotation(text="Invalid data structure", showarrow=False)
        fig.update_layout(plot_bgcolor='white', paper_bgcolor='white', height=500)
        return fig
    
    # Ensure numeric values
    df[victims_col] = pd.to_numeric(df[victims_col], errors='coerce').fillna(0)
    df = df[df[victims_col] > 0]
    
    if df.empty:
        fig = go.Figure()
        fig.add_annotation(text="No data available", showarrow=False)
        fig.update_layout(plot_bgcolor='white', paper_bgcolor='white', height=500)
        return fig
    
    # Create world map
    fig = px.choropleth(
        df,
        locations=country_col,
        locationmode='country names',
        color=victims_col,
        hover_name=country_col,
        hover_data=[victims_col],
        color_continuous_scale='Blues',
        title="",
        labels={victims_col: 'Number of Victims'}
    )
    
    fig.update_layout(
        plot_bgcolor='white',
        paper_bgcolor='white',
        height=500,
        margin=dict(l=0, r=0, t=20, b=0),
        geo=dict(
            showframe=False,
            showcoastlines=True,
            projection_type='equirectangular',
            bgcolor='rgba(0,0,0,0)'
        )
    )
    return fig

# Callback for groups chart
@app.callback(
    Output('groups-chart', 'figure'),
    Input('data-store', 'data')
)
def update_groups_chart(data):
    if not data or 'groups' not in data:
        fig = go.Figure()
        fig.add_annotation(text="No data available", showarrow=False)
        fig.update_layout(plot_bgcolor='white', paper_bgcolor='white', height=500)
        return fig
    
    groups = data['groups']
    
    if not groups:
        fig = go.Figure()
        fig.add_annotation(text="No groups data available", showarrow=False)
        fig.update_layout(plot_bgcolor='white', paper_bgcolor='white', height=500)
        return fig
    
    df = pd.DataFrame(groups)
    print(f"\n=== Groups Chart Debug ===")
    print(f"Columns: {df.columns.tolist()}")
    if not df.empty:
        print(f"Sample row: {df.iloc[0].to_dict()}")
    
    # Find columns
    name_col = None
    victims_col = None
    
    for col in df.columns:
        col_lower = col.lower()
        if 'name' in col_lower or 'group' in col_lower:
            name_col = col
        if 'victim' in col_lower or 'count' in col_lower:
            victims_col = col
    
    if not name_col or not victims_col:
        fig = go.Figure()
        fig.add_annotation(
            text=f"Invalid data structure. Columns found: {df.columns.tolist()}",
            showarrow=False
        )
        fig.update_layout(plot_bgcolor='white', paper_bgcolor='white', height=500)
        return fig
    
    # Ensure numeric values
    df[victims_col] = pd.to_numeric(df[victims_col], errors='coerce').fillna(0)
    df = df[df[victims_col] > 0].sort_values(victims_col, ascending=False).head(15)
    
    if df.empty:
        fig = go.Figure()
        fig.add_annotation(text="No data available", showarrow=False)
        fig.update_layout(plot_bgcolor='white', paper_bgcolor='white', height=500)
        return fig
    
    fig = px.bar(
        df,
        x=name_col,
        y=victims_col,
        title="",
        labels={victims_col: 'Number of Victims', name_col: 'Ransomware Group'},
        color=victims_col,
        color_continuous_scale='Reds'
    )
    
    fig.update_layout(
        plot_bgcolor='white',
        paper_bgcolor='white',
        height=500,
        margin=dict(l=50, r=50, t=20, b=120),
        xaxis={'tickangle': -45, 'categoryorder': 'total descending', 'showgrid': True, 'gridcolor': '#e0e0e0'},
        yaxis={'showgrid': True, 'gridcolor': '#e0e0e0', 'title': 'Number of Victims'},
        showlegend=False
    )
    return fig

# Callback for sectors chart
@app.callback(
    Output('sectors-chart', 'figure'),
    Input('data-store', 'data')
)
def update_sectors_chart(data):
    if not data or 'sectors' not in data:
        fig = go.Figure()
        fig.add_annotation(text="No data available", showarrow=False)
        fig.update_layout(plot_bgcolor='white', paper_bgcolor='white', height=500)
        return fig
    
    sectors = data['sectors']
    
    if not sectors:
        fig = go.Figure()
        fig.add_annotation(text="No sectors data available", showarrow=False)
        fig.update_layout(plot_bgcolor='white', paper_bgcolor='white', height=500)
        return fig
    
    df = pd.DataFrame(sectors)
    print(f"\n=== Sectors Chart Debug ===")
    print(f"Columns: {df.columns.tolist()}")
    if not df.empty:
        print(f"Sample row: {df.iloc[0].to_dict()}")
    
    # Find columns
    sector_col = None
    victims_col = None
    
    for col in df.columns:
        col_lower = col.lower()
        if 'sector' in col_lower or 'industry' in col_lower:
            sector_col = col
        if 'victim' in col_lower or 'count' in col_lower:
            victims_col = col
    
    # If not found, use first two columns as fallback
    if not victims_col or not sector_col:
        if len(df.columns) >= 2:
            sector_col = df.columns[0]
            victims_col = df.columns[1]
        else:
            fig = go.Figure()
            fig.add_annotation(
                text=f"Invalid data structure. Columns found: {df.columns.tolist()}",
                showarrow=False
            )
            fig.update_layout(plot_bgcolor='white', paper_bgcolor='white', height=500)
            return fig
    
    # Ensure numeric values
    df[victims_col] = pd.to_numeric(df[victims_col], errors='coerce').fillna(0)
    df = df[df[victims_col] > 0].sort_values(victims_col, ascending=False).head(15)
    
    if df.empty:
        fig = go.Figure()
        fig.add_annotation(text="No data available", showarrow=False)
        fig.update_layout(plot_bgcolor='white', paper_bgcolor='white', height=500)
        return fig
    
    # Create subplot with both pie and bar chart
    fig = make_subplots(
        rows=1, cols=2,
        specs=[[{"type": "pie"}, {"type": "bar"}]],
        subplot_titles=("Distribution", "Top Sectors")
    )
    
    # Pie chart
    fig.add_trace(
        go.Pie(
            labels=df[sector_col],
            values=df[victims_col],
            hole=0.4,
            name="Sectors",
            marker=dict(colors=px.colors.qualitative.Set3)
        ),
        row=1, col=1
    )
    
    # Bar chart
    fig.add_trace(
        go.Bar(
            x=df[sector_col],
            y=df[victims_col],
            name="Victims",
            marker_color='#667eea'
        ),
        row=1, col=2
    )
    
    fig.update_layout(
        plot_bgcolor='white',
        paper_bgcolor='white',
        height=500,
        margin=dict(l=50, r=50, t=50, b=100),
        showlegend=False
    )
    
    fig.update_xaxes(tickangle=-45, row=1, col=2, showgrid=True, gridcolor='#e0e0e0')
    fig.update_yaxes(row=1, col=2, showgrid=True, gridcolor='#e0e0e0', title="Number of Victims")
    
    return fig

# Callback for recent posts table with filtering
@app.callback(
    Output('recent-posts-table', 'children'),
    [Input('data-store', 'data'),
     Input('posts-group-filter', 'value'),
     Input('posts-sector-filter', 'value'),
     Input('posts-country-filter', 'value')]
)
def update_recent_posts(data, group_filter, sector_filter, country_filter):
    if not data or 'recent_posts' not in data:
        return html.Div("No data available", style={"padding": "2rem", "textAlign": "center", "color": "#666"})
    
    posts = data['recent_posts']
    
    if not posts:
        return html.Div("No recent posts available", style={"padding": "2rem", "textAlign": "center", "color": "#666"})
    
    # Apply filters
    filtered_posts = posts
    if group_filter:
        filtered_posts = [p for p in filtered_posts if p.get('group_name', '').lower() == group_filter.lower()]
    if sector_filter:
        filtered_posts = [p for p in filtered_posts if p.get('sector', '').lower() == sector_filter.lower()]
    if country_filter:
        filtered_posts = [p for p in filtered_posts if p.get('country', '').lower() == country_filter.lower()]
    
    # Limit to 20 most recent posts
    filtered_posts = filtered_posts[:20]
    
    if not filtered_posts:
        return html.Div("No posts match the selected filters", style={"padding": "2rem", "textAlign": "center", "color": "#666"})
    
    # Prepare data for table
    table_data = []
    for post in filtered_posts:
        table_data.append({
            'Date': post.get('published', 'N/A'),
            'Title': post.get('title', 'N/A'),
            'Group': post.get('group_name', 'N/A'),
            'Country': post.get('country', 'N/A'),
            'Sector': post.get('sector', 'N/A')
        })
    
    df = pd.DataFrame(table_data)
    
    return dash_table.DataTable(
        data=df.to_dict('records'),
        columns=[{"name": i, "id": i} for i in df.columns],
        style_cell={
            'textAlign': 'left',
            'padding': '12px',
            'fontFamily': 'Inter, Segoe UI',
            'fontSize': '14px',
            'border': '1px solid #e0e0e0'
        },
        style_header={
            'backgroundColor': '#667eea',
            'color': 'white',
            'fontWeight': '600',
            'textAlign': 'center',
            'border': '1px solid #667eea'
        },
        style_data={
            'whiteSpace': 'normal',
            'height': 'auto',
            'border': '1px solid #e0e0e0'
        },
        style_data_conditional=[
            {
                'if': {'row_index': 'odd'},
                'backgroundColor': '#f8f9fa'
            },
            {
                'if': {'row_index': 'even'},
                'backgroundColor': 'white'
            }
        ],
        page_size=10,
        sort_action='native',
        filter_action='native',
        style_table={'overflowX': 'auto'}
    )

# Update refresh interval
@app.callback(
    Output('interval-component', 'interval'),
    Input('refresh-interval', 'value')
)
def update_refresh_interval(value):
    if value and value >= 60:
        return value * 1000  # Convert to milliseconds
    return 300000  # Default 5 minutes

if __name__ == '__main__':
    app.run_server(debug=True, host='0.0.0.0', port=8050)
