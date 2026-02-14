import os

import requests
from dotenv import load_dotenv
import pycountry
# Load environment variables from .env file (if present)
load_dotenv()

def get_api_data(url, query_params = {}):
    """
    Sends a GET request with an API key and query strings.
    """
    # Read API key from environment for security
    api_key = os.getenv("RANSOMWARE_API_KEY")
    if not api_key:
        raise RuntimeError(
            "RANSOMWARE_API_KEY is not set. Create a .env file or set the "
            "environment variable before running the app."
        )

    # Define the headers - 'X-Api-Key' or 'Authorization' are common keys
    headers = {
        'X-Api-Key': api_key,
        'Content-Type': 'application/json'
    }
    base_url = f"https://api-pro.ransomware.live/{url}"
    print(base_url)
    try:
        # requests.get automatically encodes the query_params onto the URL
        response = requests.get(base_url, params=query_params, headers=headers)

        # Raises an HTTPError if the response was an error (4xx or 5xx)
        response.raise_for_status()

        # Return the JSON parsed result
        return response.json()

    except requests.exceptions.HTTPError as http_err:
        return f"HTTP error occurred: {http_err}"
    except Exception as err:
        return f"An error occurred: {err}"

# --- Controllers ---
def victims_over_time(group="", sector="", country="", year="", month="", date=""):
    #total victims over time
    url = "victims/"

    # Create the initial dictionary
    raw_query = {
        "group": group,
        "sector": sector,
        "country": country,
        "year": year,
        "month": month,
        "date": date
    }

    # Filter: Keep only the pairs where the value is truthy (not empty)
    query = {k: v for k, v in raw_query.items() if v}

    result = get_api_data(url, query) #TODO: process it
    
    return result

def recent_victims():
    # new victims detected in last 24h
    url = "victims/recent"
    result = get_api_data(url)
    if isinstance(result, dict) and "victims" in result:
        return result["victims"]
    return []

def list_groups_with_victims_count():
    # ransomware groups by victim count
    url = "groups"
    result = get_api_data(url)
    if isinstance(result, dict) and 'groups' in result:
        sorted_groups = sorted(result['groups'], key=lambda x: -x.get('victims', 0))
        return sorted_groups
    return []

def list_industry_with_victims_count():
    # victims by industry sector
    url = "listsectors"
    result = get_api_data(url)
    if isinstance(result, dict) and "sectors" in result:
        # print("industry : ",result)
        return result["sectors"]
    return []

def recent_cyber_attacks_posts():
    # recent cyber attacks
    url = "press/recent"
    result = get_api_data(url)
    if isinstance(result, dict) and "results" in result:
        return result["results"]
    return []

def list_countries_with_victims_count(year="2025", month=""):
    # most targeted countries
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
  print(list_counties)
  countries = []
  for country in list_counties:
    countries.append({"name":country.name, "code":country.alpha_2})
  return countries
list_countries()