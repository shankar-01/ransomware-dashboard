
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from plotly.utils import PlotlyJSONEncoder
import pandas as pd
import json

def create_victims_over_time_chart(data, title="Total Victims Over Time"):
    if not data or len(data) == 0:
        fig = go.Figure()
        fig.add_annotation(
            text="No data available",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False,
            font=dict(size=16, color="#666")
        )
        fig.update_layout(
            height=450,
            plot_bgcolor='white',
            paper_bgcolor='white',
            margin=dict(l=60, r=50, t=20, b=50)
        )
        return json.dumps(fig, cls=PlotlyJSONEncoder)
    
    df = pd.DataFrame(data)
    df['date'] = pd.to_datetime(df['date'], errors='coerce')
    df = df.sort_values('date')
    
    fig = px.line(
        df,
        x='date',
        y='victims',
        labels={'date': 'Date', 'victims': 'Number of Victims'},
        color_discrete_sequence=['#667eea'],
        line_shape='spline'
    )
    fig.update_traces(
        line=dict(width=3),
        marker=dict(size=6, color='#667eea'),
        mode='lines+markers'
    )
    fig.update_layout(
        plot_bgcolor='white',
        paper_bgcolor='white',
        hovermode='x unified',
        height=450,
        margin=dict(l=60, r=50, t=10, b=50),
        xaxis=dict(showgrid=True, gridcolor='#e0e0e0', title="Date"),
        yaxis=dict(showgrid=True, gridcolor='#e0e0e0', title="Number of Victims"),
        showlegend=False
    )
    return json.dumps(fig, cls=PlotlyJSONEncoder)

def create_countries_bar_chart(countries_data, title="Most Targeted Countries"):
    if not countries_data or len(countries_data) == 0:
        fig = go.Figure()
        fig.add_annotation(
            text="No data available",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False,
            font=dict(size=16, color="#666")
        )
        fig.update_layout(
            height=500,
            plot_bgcolor='white',
            paper_bgcolor='white',
            margin=dict(l=120, r=50, t=20, b=50)
        )
        return json.dumps(fig, cls=PlotlyJSONEncoder)
    
    df = pd.DataFrame(countries_data[:15])  
    
    if 'victims' not in df.columns:
        victims_col = None
        for col in df.columns:
            if 'victim' in col.lower() or 'count' in col.lower():
                victims_col = col
                break
        if victims_col:
            df = df.rename(columns={victims_col: 'victims'})
        else:
            fig = go.Figure()
            fig.add_annotation(text="No victims data available", showarrow=False)
            fig.update_layout(height=500, plot_bgcolor='white', paper_bgcolor='white')
            return json.dumps(fig, cls=PlotlyJSONEncoder)
    
    if 'country' not in df.columns:
        country_col = None
        for col in df.columns:
            if 'country' in col.lower() or 'name' in col.lower():
                country_col = col
                break
        if country_col:
            df = df.rename(columns={country_col: 'country'})
        else:
            fig = go.Figure()
            fig.add_annotation(text="No country data available", showarrow=False)
            fig.update_layout(height=500, plot_bgcolor='white', paper_bgcolor='white')
            return json.dumps(fig, cls=PlotlyJSONEncoder)
    
    df['victims'] = pd.to_numeric(df['victims'], errors='coerce').fillna(0)
    df = df[df['victims'] > 0]  
    
    if df.empty:
        fig = go.Figure()
        fig.add_annotation(text="No data available", showarrow=False)
        fig.update_layout(height=500, plot_bgcolor='white', paper_bgcolor='white')
        return json.dumps(fig, cls=PlotlyJSONEncoder)
    
    df = df.sort_values('victims', ascending=True)  
    
    fig = px.bar(
        df,
        x='victims',
        y='country',
        orientation='h',
        labels={'victims': 'Number of Victims', 'country': 'Country'},
        color='victims',
        color_continuous_scale='Blues'
    )
    fig.update_layout(
        plot_bgcolor='white',
        paper_bgcolor='white',
        height=500,
        margin=dict(l=120, r=50, t=10, b=50),
        yaxis={'categoryorder': 'total ascending'},
        showlegend=False,
        xaxis=dict(showgrid=True, gridcolor='#e0e0e0', title="Number of Victims"),
        yaxis_title="Country"
    )
    return json.dumps(fig, cls=PlotlyJSONEncoder)

def create_world_map_chart(countries_data, title="Geographic Distribution"):
    if not countries_data or len(countries_data) == 0:
        fig = go.Figure()
        fig.add_annotation(
            text="No data available",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False,
            font=dict(size=16, color="#666")
        )
        fig.update_layout(
            height=500,
            plot_bgcolor='white',
            paper_bgcolor='white',
            margin=dict(l=0, r=0, t=20, b=0)
        )
        return json.dumps(fig, cls=PlotlyJSONEncoder)
    
    df = pd.DataFrame(countries_data)
    
    if 'victims' not in df.columns:
        victims_col = None
        for col in df.columns:
            if 'victim' in col.lower() or 'count' in col.lower():
                victims_col = col
                break
        if victims_col:
            df = df.rename(columns={victims_col: 'victims'})
        else:
            fig = go.Figure()
            fig.add_annotation(text="No victims data available", showarrow=False)
            fig.update_layout(height=500, plot_bgcolor='white', paper_bgcolor='white')
            return json.dumps(fig, cls=PlotlyJSONEncoder)
    
    if 'country' not in df.columns:
        country_col = None
        for col in df.columns:
            if 'country' in col.lower() or 'name' in col.lower():
                country_col = col
                break
        if country_col:
            df = df.rename(columns={country_col: 'country'})
        else:
            fig = go.Figure()
            fig.add_annotation(text="No country data available", showarrow=False)
            fig.update_layout(height=500, plot_bgcolor='white', paper_bgcolor='white')
            return json.dumps(fig, cls=PlotlyJSONEncoder)
    
    df['victims'] = pd.to_numeric(df['victims'], errors='coerce').fillna(0)
    df = df[df['victims'] > 0]  
    
    if df.empty:
        fig = go.Figure()
        fig.add_annotation(text="No data available", showarrow=False)
        fig.update_layout(height=500, plot_bgcolor='white', paper_bgcolor='white')
        return json.dumps(fig, cls=PlotlyJSONEncoder)
    
    fig = px.choropleth(
        df,
        locations='country',
        locationmode='country names',
        color='victims',
        hover_name='country',
        hover_data={'victims': True, 'country': False},
        color_continuous_scale='Reds',
        labels={'victims': 'Number of Victims'}
    )
    fig.update_layout(
        plot_bgcolor='white',
        paper_bgcolor='white',
        height=500,
        margin=dict(l=0, r=0, t=10, b=0),
        geo=dict(
            showframe=False,
            showcoastlines=True,
            projection_type='equirectangular',
            bgcolor='rgba(0,0,0,0)',
            showcountries=True,
            countrycolor='#e0e0e0'
        )
    )
    return json.dumps(fig, cls=PlotlyJSONEncoder)

def create_groups_bar_chart(groups_data, title="Ransomware Groups by Victim Count"):
    if not groups_data or len(groups_data) == 0:
        fig = go.Figure()
        fig.add_annotation(
            text="No data available",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False,
            font=dict(size=16, color="#666")
        )
        fig.update_layout(
            height=500,
            plot_bgcolor='white',
            paper_bgcolor='white',
            margin=dict(l=50, r=50, t=20, b=120)
        )
        return json.dumps(fig, cls=PlotlyJSONEncoder)
    
    df = pd.DataFrame(groups_data[:15])  
    
    if 'victims' not in df.columns:
        victims_col = None
        for col in df.columns:
            if 'victim' in col.lower() or 'count' in col.lower():
                victims_col = col
                break
        if victims_col:
            df = df.rename(columns={victims_col: 'victims'})
        else:
            fig = go.Figure()
            fig.add_annotation(text="No victims data available", showarrow=False)
            fig.update_layout(height=500, plot_bgcolor='white', paper_bgcolor='white')
            return json.dumps(fig, cls=PlotlyJSONEncoder)
    
    if 'group' not in df.columns:
        group_col = None
        for col in df.columns:
            if 'group' in col.lower() or 'name' in col.lower():
                group_col = col
                break
        if group_col:
            df = df.rename(columns={group_col: 'group'})
        else:
            fig = go.Figure()
            fig.add_annotation(text="No group data available", showarrow=False)
            fig.update_layout(height=500, plot_bgcolor='white', paper_bgcolor='white')
            return json.dumps(fig, cls=PlotlyJSONEncoder)
    
    df['victims'] = pd.to_numeric(df['victims'], errors='coerce').fillna(0)
    df = df[df['victims'] > 0]  
    
    if df.empty:
        fig = go.Figure()
        fig.add_annotation(text="No data available", showarrow=False)
        fig.update_layout(height=500, plot_bgcolor='white', paper_bgcolor='white')
        return json.dumps(fig, cls=PlotlyJSONEncoder)
    
    df = df.sort_values('victims', ascending=False)
    
    fig = px.bar(
        df,
        x='group',
        y='victims',
        labels={'victims': 'Number of Victims', 'group': 'Ransomware Group'},
        color='victims',
        color_continuous_scale='Reds'
    )
    fig.update_layout(
        plot_bgcolor='white',
        paper_bgcolor='white',
        height=500,
        margin=dict(l=50, r=50, t=10, b=120),
        xaxis={'tickangle': -45, 'categoryorder': 'total descending', 'showgrid': True, 'gridcolor': '#e0e0e0'},
        yaxis={'showgrid': True, 'gridcolor': '#e0e0e0', 'title': 'Number of Victims'},
        showlegend=False
    )
    return json.dumps(fig, cls=PlotlyJSONEncoder)

def create_sectors_chart(sectors_data, title="Victims by Industry Sector"):
    if not sectors_data or len(sectors_data) == 0:
        fig = go.Figure()
        fig.add_annotation(
            text="No data available",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False,
            font=dict(size=16, color="#666")
        )
        fig.update_layout(
            height=500,
            plot_bgcolor='white',
            paper_bgcolor='white',
            margin=dict(l=50, r=50, t=50, b=100)
        )
        return json.dumps(fig, cls=PlotlyJSONEncoder)
    
    df = pd.DataFrame(sectors_data[:15])  
    
    if 'victims' not in df.columns:
        victims_col = None
        for col in df.columns:
            if 'victim' in col.lower() or 'count' in col.lower():
                victims_col = col
                break
        if victims_col:
            df = df.rename(columns={victims_col: 'victims'})
        else:
            fig = go.Figure()
            fig.add_annotation(text="No victims data available", showarrow=False)
            fig.update_layout(height=500, plot_bgcolor='white', paper_bgcolor='white')
            return json.dumps(fig, cls=PlotlyJSONEncoder)
    
    if 'sector' not in df.columns:
        sector_col = None
        for col in df.columns:
            if 'sector' in col.lower() or 'industry' in col.lower():
                sector_col = col
                break
        if sector_col:
            df = df.rename(columns={sector_col: 'sector'})
        else:
            fig = go.Figure()
            fig.add_annotation(text="No sector data available", showarrow=False)
            fig.update_layout(height=500, plot_bgcolor='white', paper_bgcolor='white')
            return json.dumps(fig, cls=PlotlyJSONEncoder)
    
    df['victims'] = pd.to_numeric(df['victims'], errors='coerce').fillna(0)
    df = df[df['victims'] > 0]  
    
    if df.empty:
        fig = go.Figure()
        fig.add_annotation(text="No data available", showarrow=False)
        fig.update_layout(height=500, plot_bgcolor='white', paper_bgcolor='white')
        return json.dumps(fig, cls=PlotlyJSONEncoder)
    
    df = df.sort_values('victims', ascending=False)
    
    fig = make_subplots(
        rows=1, cols=2,
        specs=[[{"type": "pie"}, {"type": "bar"}]],
        horizontal_spacing=0.15,
        column_widths=[0.4, 0.6]
    )
    
    fig.add_trace(
        go.Pie(
            labels=df['sector'],
            values=df['victims'],
            hole=0.5,
            name="Sectors",
            marker=dict(
                colors=['#667eea', '#764ba2', '#f093fb', '#4facfe', '#00f2fe', 
                       '#43e97b', '#fa709a', '#fee140', '#30cfd0', '#a8edea',
                       '#fed6e3', '#ffecd2', '#fcb69f', '#ff9a9e', '#fecfef'],
                line=dict(color='#ffffff', width=2)
            ),
            textinfo='percent',
            textposition='inside',
            textfont=dict(size=11, color='white', family='Arial Black')
        ),
        row=1, col=1
    )
    
    fig.add_trace(
        go.Bar(
            x=df['sector'],
            y=df['victims'],
            name="Victims",
            marker=dict(
                color='#667eea',
                line=dict(color='#5568d3', width=1)
            ),
            text=df['victims'],
            textposition='outside',
            textfont=dict(size=10, color='#333')
        ),
        row=1, col=2
    )
    
    fig.update_layout(
        plot_bgcolor='white',
        paper_bgcolor='white',
        height=500,
        margin=dict(l=20, r=20, t=10, b=100),
        showlegend=False
    )
    
    fig.update_xaxes(
        tickangle=-45,
        row=1,
        col=2,
        showgrid=True,
        gridcolor='#e0e0e0',
        tickfont=dict(size=10)
    )
    fig.update_yaxes(
        row=1,
        col=2,
        showgrid=True,
        gridcolor='#e0e0e0',
        title="Number of Victims",
        titlefont=dict(size=12)
    )
    
    return json.dumps(fig, cls=PlotlyJSONEncoder)
