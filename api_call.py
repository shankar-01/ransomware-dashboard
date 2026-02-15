import os

import requests
from dotenv import load_dotenv
import pycountry
load_dotenv()

def get_api_data(url, query_params = {}):
    api_key = os.getenv("RANSOMWARE_API_KEY")
    if not api_key:
        raise RuntimeError(
            "RANSOMWARE_API_KEY is not set. Create a .env file or set the "
            "environment variable before running the app."
        )

    headers = {
        'X-Api-Key': api_key,
        'Content-Type': 'application/json'
    }
    base_url = f"https://api-pro.ransomware.live/{url}"
    try:
        response = requests.get(base_url, params=query_params, headers=headers)

        response.raise_for_status()

        return response.json()

    except requests.exceptions.HTTPError as http_err:
        return f"HTTP error occurred: {http_err}"
    except Exception as err:
        return f"An error occurred: {err}"

def victims_over_time(group="", sector="", country="", year="", month="", date=""):
    url = "victims/"

    raw_query = {
        "group": group,
        "sector": sector,
        "country": country,
        "year": year,
        "month": month,
        "date": date
    }

    query = {k: v for k, v in raw_query.items() if v}

    result = get_api_data(url, query) 
    
    return result

def recent_victims():
    url = "victims/recent"
    result = get_api_data(url)
    if isinstance(result, dict) and "victims" in result:
        return result["victims"]
    return []

def list_groups_with_victims_count():
    url = "groups"
    result = get_api_data(url)
    if isinstance(result, dict) and 'groups' in result:
        sorted_groups = sorted(result['groups'], key=lambda x: -x.get('victims', 0))
        return sorted_groups
    return []

def list_industry_with_victims_count():
    url = "listsectors"
    result = get_api_data(url)
    if isinstance(result, dict) and "sectors" in result:
        return result["sectors"]
    return []

def recent_cyber_attacks_posts():
    url = "press/recent"
    result = get_api_data(url)
    if isinstance(result, dict) and "results" in result:
        return result["results"]
    return []

def list_countries_with_victims_count(year="2025", month=""):
    result = victims_over_time(year=year, month=month)["victims"]
    counts = {}
    for item in result:
        if item["country"] in counts:
            counts[item["country"]] += 1
        else:
            counts[item["country"]] = 1
    list_countries = []
    for country, count in counts.items():
        list_countries.append({"country":country, "victims":count})
    return list_countries

def list_countries():
    list_counties = pycountry.countries.search_fuzzy('')
    countries = []
    for country in list_counties:
        countries.append({"name":country.name, "code":country.alpha_2})
    return countries

def cisa_ransomware_kve():
    url = "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"
    response = requests.get(url)
    if response.status_code == 200:
        json_data = response.json()
        vulnerabilities = json_data["vulnerabilities"]
        ransomware_vulnerabilities = [v for v in vulnerabilities if v["knownRansomwareCampaignUse"] == "Known"]
        return ransomware_vulnerabilities
    return []
