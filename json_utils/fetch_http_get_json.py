
import requests
import json


def fetch_data(base_url, user_agent, filename, headers=None):
    """
    Sends a GET request with a list of IDs and pretty prints the JSON response.

    :param base_url: API endpoint URL
    :param ids: List of IDs to send
    :param headers: Optional headers (dict)
    """
    try:
        response = requests.get(base_url, headers=headers)
        response.raise_for_status()  # raise error for bad status codes
        data = response.json()
        pretty_data = json.dumps(data, indent=4)
       
        with open(filename, "w") as file:
            file.write(pretty_data)
    except requests.exceptions.RequestException as e:
        print(f"Request failed: {e}")
    except json.JSONDecodeError:
        print("Response is not valid JSON")