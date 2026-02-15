from flask import Flask, render_template, jsonify, request
import pandas as pd
from datetime import datetime
import api_call
import pycountry
import chart_generator

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'  

@app.route('/')
def index():
    
    try:
        
        group = request.args.get('group', '')
        sector = request.args.get('sector', '')
        country = request.args.get('country', '')
        year = request.args.get('year', '')
        month = request.args.get('month', '')
        view_type = request.args.get('view_type', 'month')
        
        
        if month and '-' in month:
            
            parts = month.split('-')
            if len(parts) == 2:
                year = parts[0]
                month = parts[1]
        
        if not year and not month:
            today = datetime.now()
            year = str(today.year)
            month = str(today.month).zfill(2)
        
        
        recent_victims = api_call.recent_victims()
        groups = api_call.list_groups_with_victims_count()
        sectors = api_call.list_industry_with_victims_count()
        
        
        countries = api_call.list_countries_with_victims_count(year=year, month=month)
        
        
        converted_countries = []
        for country_data in countries:
            country_code = country_data.get('country', '')
            victims_count = country_data.get('victims', 0)
            country_name = country_code
            try:
                if country_code and len(country_code) == 2:
                    country_obj = pycountry.countries.get(alpha_2=country_code.upper())
                    if country_obj:
                        country_name = country_obj.name
            except:
                pass
            converted_countries.append({
                'country': country_name,
                'country_code': country_code,
                'victims': victims_count
            })
        
        
        victims_ot_result = api_call.victims_over_time(
            group=group, sector=sector, country=country, year=year, month=month
        )
        
        
        victims_ot_data = []
        if isinstance(victims_ot_result, dict):
            victims = victims_ot_result.get('victims', [])
        elif isinstance(victims_ot_result, list):
            victims = victims_ot_result
        else:
            victims = []
        
        if victims:
            df = pd.DataFrame(victims)
            date_col = None
            for col in df.columns:
                col_lower = col.lower()
                if 'date' in col_lower or 'published' in col_lower or 'time' in col_lower or 'created' in col_lower:
                    date_col = col
                    break
            
            if date_col:
                df['date'] = pd.to_datetime(df[date_col], errors='coerce')
                df = df.dropna(subset=['date'])
                
                
                if year:
                    df = df[df['date'].dt.year == int(year)]
                if month:
                    
                    month_str = str(month)
                    if '-' in month_str:
                        
                        month_str = month_str.split('-')[1]
                    try:
                        month_int = int(month_str)
                        if 1 <= month_int <= 12:
                            df = df[df['date'].dt.month == month_int]
                        else:
                            df = pd.DataFrame()
                    except ValueError:
                        
                        pass
                
                if not df.empty:
                    df = df.sort_values('date')
                    daily_counts = df.groupby(df['date'].dt.date).size().reset_index(name='count')
                    daily_counts.columns = ['date', 'victims']
                    daily_counts['date'] = daily_counts['date'].astype(str)
                    victims_ot_data = daily_counts.to_dict('records')
        
        
        posts = api_call.recent_cyber_attacks_posts()
        table_data = []
        for post in posts[:20]:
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
        
        
        cisa_vulns = api_call.cisa_ransomware_kve()
        cisa_vulns.sort(key=lambda x: x.get('dateAdded', ''), reverse=True)
        
        
        victims_chart_json = chart_generator.create_victims_over_time_chart(victims_ot_data)
        countries_chart_json = chart_generator.create_countries_bar_chart(converted_countries)
        world_map_chart_json = chart_generator.create_world_map_chart(converted_countries)
        groups_chart_json = chart_generator.create_groups_bar_chart(groups)
        sectors_chart_json = chart_generator.create_sectors_chart(sectors)
        
        filter_groups = [{'label': g.get('group', 'Unknown'), 'value': g.get('group', '')} for g in groups]
        filter_sectors = [{'label': s.get('sector', 'Unknown'), 'value': s.get('sector', '')} for s in sectors]
        filter_countries = [{'label': c.get('name', 'Unknown'), 'value': c.get('code', '')} 
                           for c in api_call.list_countries()]
        
        today = datetime.now()
        current_year = today.year
        current_month = today.month
        
        year_options = []
        for y in range(current_year, current_year - 11, -1):
            year_options.append(y)
        
        month_options = []
        month_names = ['January', 'February', 'March', 'April', 'May', 'June',
                      'July', 'August', 'September', 'October', 'November', 'December']
        for i in range(12):
            m = current_month - i
            y = current_year
            if m <= 0:
                m += 12
                y -= 1
            month_options.append({
                'value': f'{y}-{str(m).zfill(2)}',
                'label': f'{month_names[m-1]} {y}'
            })
        
        return render_template('dashboard.html',
            recent_victims_count=len(recent_victims),
            total_groups=len(groups),
            total_sectors=len(sectors),
            last_updated=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            
            victims_chart=victims_chart_json,
            countries_chart=countries_chart_json,
            world_map_chart=world_map_chart_json,
            groups_chart=groups_chart_json,
            sectors_chart=sectors_chart_json,
            
            recent_posts=table_data,
            cisa_vulnerabilities=cisa_vulns,
            
            filter_groups=filter_groups,
            filter_sectors=filter_sectors,
            filter_countries=filter_countries,
            
            current_group=group,
            current_sector=sector,
            current_country=country,
            current_year=year,
            current_month=month if month and len(str(month)) <= 2 else str(datetime.now().month).zfill(2),
            current_view_type=view_type,
            
            year_options=year_options,
            month_options=month_options
        )
    except Exception as e:
        return f"Error: {str(e)}", 500

@app.route('/health')
def health():
    return jsonify({'status': 'healthy', 'service': 'ransomware-dashboard'}), 200

@app.route('/api/kpis')
def get_kpis():
    try:
        recent_victims = api_call.recent_victims()
        groups = api_call.list_groups_with_victims_count()
        sectors = api_call.list_industry_with_victims_count()
        return jsonify({
            'recent_victims': len(recent_victims),
            'total_groups': len(groups),
            'total_sectors': len(sectors),
            'last_updated': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/cisa-vulnerabilities')
def get_cisa_vulnerabilities():
    try:
        vulnerabilities = api_call.cisa_ransomware_kve()
        return jsonify({'vulnerabilities': vulnerabilities})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=8050)
