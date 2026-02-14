"""
Flask Application for Ransomware Threat Intelligence Dashboard
Pure Flask implementation with HTML templates and JavaScript charts
"""
from flask import Flask, render_template, jsonify, request
import pandas as pd
from datetime import datetime
import api_call
import pycountry

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'  # Change this in production

# Flask Routes - Pages
@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('dashboard.html')

@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'service': 'ransomware-dashboard'}), 200

# Flask Routes - API Endpoints
@app.route('/api/kpis')
def get_kpis():
    """Get KPI data"""
    try:
        recent_victims = api_call.recent_victims()
        groups = api_call.list_groups_with_victims_count()
        sectors = api_call.list_industry_with_victims_count()
        print("recent_victims ", recent_victims)
        print("groups ", groups)
        print("sectors ", sectors)
        return jsonify({
            'recent_victims': len(recent_victims),
            'total_groups': len(groups),
            'total_sectors': len(sectors),
            'last_updated': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/groups')
def get_groups():
    """Get ransomware groups data"""
    try:
        groups = api_call.list_groups_with_victims_count()
        return jsonify({'groups': groups[:15]})  # Top 15
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/countries')
def get_countries():
    """Get countries data"""
    try:
        year = request.args.get('year', '')
        month = request.args.get('month', '')
        
        # If no year provided, default to current year
        if not year:
            year = str(datetime.now().year)
        
        countries = api_call.list_countries_with_victims_count(year=year, month=month)
        
        # Convert alpha_2 codes to country names
        converted_countries = []
        for country_data in countries:
            country_code = country_data.get('country', '')
            victims_count = country_data.get('victims', 0)
            
            # Try to convert alpha_2 code to country name
            country_name = country_code  # Default to code if conversion fails
            try:
                if country_code and len(country_code) == 2:
                    # Try to get country by alpha_2 code
                    country_obj = pycountry.countries.get(alpha_2=country_code.upper())
                    if country_obj:
                        country_name = country_obj.name
                elif country_code:
                    # If it's not a 2-letter code, try to find it using fuzzy search
                    try:
                        matches = pycountry.countries.search_fuzzy(country_code)
                        if matches:
                            country_name = matches[0].name
                    except LookupError:
                        pass
            except (KeyError, LookupError, AttributeError, TypeError):
                # If conversion fails, keep the original code
                country_name = country_code
            
            converted_countries.append({
                'country': country_name,
                'country_code': country_code,  # Keep original code for reference
                'victims': victims_count
            })
        
        return jsonify({'countries': converted_countries})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/sectors')
def get_sectors():
    """Get sectors data"""
    try:
        sectors = api_call.list_industry_with_victims_count()
        return jsonify({'sectors': sectors[:15]})  # Top 15
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/victims-over-time')
def get_victims_over_time():
    """Get victims over time data"""
    try:
        group = request.args.get('group', '')
        sector = request.args.get('sector', '')
        country = request.args.get('country', '')
        year = request.args.get('year', '')
        month = request.args.get('month', '')
        
        result = api_call.victims_over_time(
            group=group,
            sector=sector,
            country=country,
            year=year,
            month=month
        )
        
        # Process the data
        if isinstance(result, dict):
            if 'victims' in result:
                victims = result['victims']
            elif 'result' in result:
                victims = result['result']
            else:
                victims = []
        elif isinstance(result, list):
            victims = result
        else:
            victims = []
        
        # Convert to DataFrame and process dates
        if victims:
            df = pd.DataFrame(victims)
            
            # Find date column
            date_col = None
            for col in df.columns:
                col_lower = col.lower()
                if 'date' in col_lower or 'published' in col_lower or 'time' in col_lower or 'created' in col_lower:
                    date_col = col
                    break
            
            if date_col:
                df['date'] = pd.to_datetime(df[date_col], errors='coerce')
                df = df.dropna(subset=['date'])
                
                # Apply strict year and month filtering on the backend
                # Both filters must match exactly when both are provided
                if year:
                    year_int = int(year)
                    df = df[df['date'].dt.year == year_int]
                
                if month:
                    month_int = int(month)
                    # Ensure month is between 1-12
                    if 1 <= month_int <= 12:
                        df = df[df['date'].dt.month == month_int]
                    else:
                        df = pd.DataFrame()  # Invalid month, return empty
                
                if not df.empty:
                    df = df.sort_values('date')
                    daily_counts = df.groupby(df['date'].dt.date).size().reset_index(name='count')
                    daily_counts.columns = ['date', 'victims']
                    daily_counts['date'] = daily_counts['date'].astype(str)
                    return jsonify({'data': daily_counts.to_dict('records')})
        
        return jsonify({'data': []})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/recent-posts')
def get_recent_posts():
    """Get recent posts data"""
    try:
        
        posts = api_call.recent_cyber_attacks_posts()
        
        # Format for table - only important fields
        table_data = []
        for post in posts[:20]:  # Limit to 20
            # Get ransomware group if available
            ransomware_group = 'N/A'
            if post.get('ransomware') and isinstance(post.get('ransomware'), dict):
                ransomware_group = post.get('ransomware', {}).get('group', 'N/A')
            
            table_data.append({
                'Date': post.get('date', 'N/A'),
                'Victim': post.get('victim', 'N/A'),
                'Country': post.get('country', 'N/A'),
                'Ransomware Group': ransomware_group,
                'Title': post.get('title', 'N/A'),
            })
        return jsonify({'posts': table_data})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/filter-options')
def get_filter_options():
    """Get filter options for dropdowns"""
    try:
        groups = api_call.list_groups_with_victims_count()
        sectors = api_call.list_industry_with_victims_count()
        countries = api_call.list_countries()
        
        return jsonify({
            'groups': [{'label': g.get('group', 'Unknown'), 'value': g.get('group', '')} for g in groups],
            'sectors': [{'label': s.get('sector', 'Unknown'), 'value': s.get('sector', '')} for s in sectors],
            'countries': [{'label': c.get('name', 'Unknown'), 'value': c.get('code', '')} for c in countries]
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=8050)
