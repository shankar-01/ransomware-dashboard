# Ransomware Dashboard

A comprehensive web-based dashboard for monitoring and analyzing ransomware attacks, providing real-time insights into ransomware groups, victims, geographic distribution, and industry sectors.

## Features

### 📊 Dashboard Components

- **Key Performance Indicators (KPIs)**
  - Recent victims count
  - Total ransomware groups tracked
  - Total industry sectors affected
  - Last updated timestamp

- **Interactive Visualizations**
  - **Victims Over Time**: Line chart showing the trend of ransomware attacks over time
  - **Geographic Distribution**: World map visualization showing ransomware attacks by country
  - **Top Countries**: Horizontal bar chart displaying the most targeted countries
  - **Ransomware Groups**: Bar chart showing active groups ranked by victim count
  - **Industry Sectors**: Combined pie and bar chart showing victims by industry sector

- **Data Tables**
  - **Recent Cyber Attacks**: Table displaying the latest 20 ransomware incidents with details including:
    - Date
    - Victim name
    - Country
    - Ransomware group
    - Title/description
  - **CISA Vulnerabilities**: Table showing known exploited vulnerabilities that are actively used in ransomware campaigns

- **Advanced Filtering**
  - Filter by ransomware group
  - Filter by industry sector
  - Filter by country
  - Filter by year and month
  - View type selection (monthly/daily)

## APIs Used

### 1. Ransomware.live API
- **Base URL**: `https://api-pro.ransomware.live/`
- **Authentication**: Requires API key (X-Api-Key header)
- **Endpoints Used**:
  - `/victims/` - Get victims data with optional filters (group, sector, country, year, month, date)
  - `/victims/recent` - Get recent victims
  - `/groups` - List all ransomware groups with victim counts
  - `/listsectors` - List all industry sectors with victim counts
  - `/press/recent` - Get recent cyber attack posts/press releases

### 2. CISA Known Exploited Vulnerabilities API
- **Base URL**: `https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json`
- **Authentication**: None required (public API)
- **Purpose**: Retrieves vulnerabilities that are known to be exploited in ransomware campaigns
- **Filter**: The dashboard filters vulnerabilities where `knownRansomwareCampaignUse` is set to "Known"

## ETL Pipeline

The application implements an **Extract, Transform, Load (ETL)** pipeline to process ransomware data from multiple sources and present it in a unified dashboard format.

### Extract Phase
The extraction phase (`api_call.py`) retrieves raw data from external APIs:

- **Ransomware.live API**: 
  - Extracts victims data, groups, sectors, and recent cyber attack posts
  - Uses authenticated API calls with API key in headers
  - Handles multiple endpoints with query parameters for filtering

- **CISA API**:
  - Extracts known exploited vulnerabilities JSON feed
  - Public API, no authentication required
  - Filters vulnerabilities specifically used in ransomware campaigns

### Transform Phase
The transformation phase (`app.py`) processes and enriches the extracted data:

- **Data Normalization**:
  - Converts country codes (ISO 2-letter) to full country names using `pycountry`
  - Standardizes date formats and handles timezone conversions
  - Validates and cleans data fields

- **Data Aggregation**:
  - Groups victims by date for time-series analysis
  - Counts victims by country, group, and sector
  - Calculates daily/monthly statistics
  - Sorts and ranks data (e.g., top countries, top groups)

- **Data Filtering**:
  - Applies user-selected filters (group, sector, country, year, month)
  - Filters CISA vulnerabilities to only show ransomware-related entries
  - Limits recent posts to top 20 entries

- **Data Structuring**:
  - Converts data to pandas DataFrames for efficient processing
  - Transforms data into chart-ready formats (JSON)
  - Structures data for table display

### Load Phase
The load phase presents the transformed data to end users:

- **Visualization Generation** (`chart_generator.py`):
  - Creates interactive Plotly charts (line, bar, pie, choropleth maps)
  - Converts charts to JSON format for embedding in HTML
  - Handles empty data scenarios gracefully

- **Dashboard Rendering** (`app.py` + `templates/dashboard.html`):
  - Renders Flask templates with processed data
  - Embeds interactive charts in the web interface
  - Displays data tables with formatted information
  - Provides real-time filtering and updates

### ETL Flow Diagram

```
External APIs
    ↓
[Extract] api_call.py
    ↓
Raw JSON Data
    ↓
[Transform] app.py + pandas
    ↓
Processed & Aggregated Data
    ↓
[Load] chart_generator.py + Flask Templates
    ↓
Interactive Dashboard (HTML + Charts)
```

### Key ETL Features

- **Real-time Processing**: Data is extracted and transformed on each dashboard request
- **Error Handling**: Graceful handling of API failures and missing data
- **Data Validation**: Ensures data quality before visualization
- **Efficient Processing**: Uses pandas for fast data manipulation and aggregation
- **Scalable Design**: Modular structure allows easy addition of new data sources

## Prerequisites

- Python 3.7 or higher
- pip (Python package manager)
- Ransomware.live API key (get one from [ransomware.live](https://ransomware.live))

## Installation

1. **Clone or download the repository**
   ```bash
   cd ransomware-dashboard
   ```

2. **Create a virtual environment** (recommended)
   ```bash
   python -m venv .venv
   ```

3. **Activate the virtual environment**
   
   On Windows:
   ```bash
   .venv\Scripts\activate
   ```
   
   On macOS/Linux:
   ```bash
   source .venv/bin/activate
   ```

4. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

## Configuration

1. **Create a `.env` file** in the root directory of the project:
   ```bash
   touch .env
   ```

2. **Add your Ransomware.live API key** to the `.env` file:
   ```
   RANSOMWARE_API_KEY=your_api_key_here
   ```

   **Important**: The `.env` file is excluded from version control. Never commit your API key to the repository.

## Running the Application

1. **Ensure your virtual environment is activated** (if using one)

2. **Run the Flask application**:
   ```bash
   python app.py
   ```

3. **Access the dashboard**:
   - Open your web browser and navigate to: `http://localhost:8050`
   - The dashboard will be available at the root URL (`/`)

## API Endpoints

The application also provides REST API endpoints:

- **Health Check**: `GET /health`
  - Returns the health status of the service

- **KPIs**: `GET /api/kpis`
  - Returns key performance indicators (recent victims, total groups, total sectors, last updated)

- **CISA Vulnerabilities**: `GET /api/cisa-vulnerabilities`
  - Returns a JSON list of CISA vulnerabilities related to ransomware

## Project Structure

```
ransomware-dashboard/
├── app.py                 # Main Flask application
├── api_call.py            # API integration functions
├── chart_generator.py     # Plotly chart generation functions
├── requirements.txt       # Python dependencies
├── .env                   # Environment variables (not in git)
├── README.md             # This file
├── static/
│   └── style.css         # Custom CSS styles
└── templates/
    └── dashboard.html    # Main dashboard template
```

## Dependencies

- **Flask** (3.0.0) - Web framework
- **pandas** (2.1.4) - Data manipulation and analysis
- **requests** (2.31.0) - HTTP library for API calls
- **python-dotenv** (1.0.1) - Environment variable management
- **pycountry** (23.12.11) - Country code conversion
- **plotly** (5.18.0) - Interactive chart generation

## Usage Tips

- Use the filter options in the dashboard to narrow down data by group, sector, country, or time period
- The dashboard automatically loads data for the current month/year by default
- Charts are interactive - hover over data points for detailed information
- The world map visualization allows you to see global ransomware attack patterns
- CISA vulnerabilities are sorted by date added (newest first)

## Troubleshooting

### API Key Error
If you see an error about `RANSOMWARE_API_KEY` not being set:
- Ensure you've created a `.env` file in the project root
- Verify the API key is correctly formatted in the `.env` file
- Make sure you're using the correct API key from ransomware.live

### Port Already in Use
If port 8050 is already in use, you can modify the port in `app.py`:
```python
app.run(debug=True, host='0.0.0.0', port=YOUR_PORT)
```

### No Data Displayed
- Check your internet connection
- Verify your API key is valid and has proper permissions
- Check the browser console for any JavaScript errors

## Security Notes

- Never commit your `.env` file or API keys to version control
- The `.env` file is already included in `.gitignore`
- Keep your API key secure and rotate it if compromised

## License

This project is provided as-is for educational and monitoring purposes.

## Contributing

Contributions, issues, and feature requests are welcome!

## Support

For issues related to:
- **Ransomware.live API**: Contact [ransomware.live](https://ransomware.live)
- **CISA API**: Visit [CISA's website](https://www.cisa.gov/known-exploited-vulnerabilities-catalog)
