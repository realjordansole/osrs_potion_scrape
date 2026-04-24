import requests
import json
import time
import os
from colorama import Fore, Style, init



MAKE_REQUEST=False
MAKE_LATEST_REQUEST=True
ID_FILES='osrs_potion_id.json'
MAPPING_RESPONSE_FILE="mapping_response.json"
LATEST_RESPONSE_FILE="latest_response.json"
PRICES_PER_ITEM_FILE="potion_prices.json"
PRICE_PER_PORTION_FILE="price_per_portion.json"
BEST_PRICE_FILE="official_best_prices.json"
GLOBAL_DICT = {}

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

def read_json_file(filename):
    data = {}
    try:
        with open(filename, 'r', encoding='utf-8') as file:
            data = json.load(file)
    except json.JSONDecodeError:
        print("File is not valid JSON")
    return data

def filter_json(json_arr, keyword):
    filtered = list(filter(lambda entry: keyword in entry.get("name", ""), json_arr))
    filtered_json = json.dumps(filtered, indent=4)
    
    return filtered_json



def append_to_json_id_file(new_entry):
    # Load existing data
    if not os.path.exists(ID_FILES) or os.stat(ID_FILES).st_size == 0:
        data = {}
    else:
        with open(ID_FILES, 'r') as file:
            try:
                data = json.load(file)
            except json.JSONDecodeError:
                data = {}

    # new_entry is like {"Super strength": [...]}
    for key, value in new_entry.items():
        data[key] = value  # overwrite if exists, add if not

    # Write back
    with open(ID_FILES, 'w') as file:
        json.dump(data, file, indent=4)
        


def format_new_entries(filter_data, item: str):
    entry = {item: {}}
   
    filtered_json_obj = json.loads(filter_data)

    for potion in filtered_json_obj:
        dose = potion["name"][-2]   # still assuming format like "Super strength(1)"
        entry[item][dose] = potion["id"]

    return entry

def enrich_with_prices(potion_file, price_file, output_file):
    # Load potion data
    with open(potion_file, 'r') as f:
        potions = json.load(f)

    # Load price data
    with open(price_file, 'r') as f:
        price_data = json.load(f)["data"]

    result = {}
    for potion_name, doses in potions.items():
        result[potion_name] = {}

        for dose, item_id in doses.items():
            item_id_str = str(item_id)

            price_info = price_data.get(item_id_str)

            if price_info and price_info["high"] is not None:
                result[potion_name][dose] = price_info["high"]
            else:
                result[potion_name][dose] = None  # or skip

    # Write output
    with open(output_file, 'w') as f:
        json.dump(result, f, indent=4)
    

def compute_price_per_dose(input_file, output_file):
    with open(input_file, 'r') as f:
        data = json.load(f)

    result = {}

    for potion, doses in data.items():
        result[potion] = {}

        for dose, price in doses.items():
            dose_int = int(dose)

            if price is not None:
                result[potion][dose] = round(price / dose_int, 2)
            else:
                result[potion][dose] = None

    with open(output_file, 'w') as f:
        json.dump(result, f, indent=4)

def compute_decant_profit(price_file, output_file):
    with open(price_file, 'r') as f:
        data = json.load(f)

    result = {}

    for potion, doses in data.items():
        # Ensure all needed doses exist
        if not all(str(d) in doses for d in [1, 2, 3, 4]):
            continue

        p1 = doses["1"]
        p2 = doses["2"]
        p3 = doses["3"]
        p4 = doses["4"]

        # Skip if any missing
        if None in (p1, p2, p3, p4):
            continue

        strategies = {
            "4x1_dose": 4 * p1,
            "2x2_dose": 2 * p2,
            "3+1_dose": p3 + p1
        }

        best_method = None
        best_profit = float("-inf")

        for method, cost in strategies.items():
            profit = (p4 - cost) * 0.98

            if profit > best_profit:
                best_profit = profit
                best_method = method

        result[potion] = {
            "price_4_dose": p4,
            "best_method": best_method,
            "cost_to_make": strategies[best_method],
            "profit": best_profit,
            "all_methods": {
                method: p4 - cost for method, cost in strategies.items()
            }
        }

    with open(output_file, 'w') as f:
        json.dump(result, f, indent=4)

def print_top_5_profits(profit_file):
    init()
    with open(profit_file, 'r') as f:
        data = json.load(f)

    # Convert to list of (potion, profit_data)
    items = list(data.items())

    # Sort by profit descending
    items.sort(key=lambda x: x[1]["profit"], reverse=True)

    # Take top 5
    top_5 = items[:8]

    # Print cleanly
    for i, (potion, info) in enumerate(top_5, start=1):
        print(f"{i}. {potion}")
        print(f"   Profit: {info['profit']} (Double Check With Flipping Utlilities Plugin)")
        print(f"   Method: {info['best_method']}")
        print(f"   Cost to make: {info['cost_to_make']}")
        print(Fore.LIGHTMAGENTA_EX + f"   4-dose price: {info['price_4_dose']}" + Style.RESET_ALL)
        print()

if __name__ == "__main__":
    mapping_url = "https://prices.runescape.wiki/api/v1/osrs/mapping"
    latest_url = "https://prices.runescape.wiki/api/v1/osrs/latest"
    user_agent= "discord: RoachStomper | Obtaining Potion Prices"
    
    interest_list = ["Super strength", "Super attack", "Prayer potion", "Super combat", "Super energy",
                    "Super restore", "Superantipoison", "Divine magic potion", "Divine ranging potion", "Divine super combat potion",
                    "Divine super combat potion", "Divine super defence potion", "Ranging potion","Stamina potion"]

    # If need to grab new potion ids
    if MAKE_REQUEST:
        fetch_data(mapping_url, user_agent, MAPPING_RESPONSE_FILE)
        # sleep to allow file to close in time
        time.sleep(4)

    # Read from file to not perform new API call.
    json_resposne = read_json_file(MAPPING_RESPONSE_FILE)


    for entry in interest_list:
        filtered_json=filter_json(json_resposne, entry)
        even_more_filtered = format_new_entries(filtered_json, entry)
        append_to_json_id_file(even_more_filtered)

    if MAKE_LATEST_REQUEST:
        fetch_data(latest_url, user_agent, LATEST_RESPONSE_FILE)

    enrich_with_prices(ID_FILES, LATEST_RESPONSE_FILE, PRICES_PER_ITEM_FILE)

    compute_price_per_dose(PRICES_PER_ITEM_FILE, PRICE_PER_PORTION_FILE)
    compute_decant_profit(PRICES_PER_ITEM_FILE, BEST_PRICE_FILE)
    print_top_5_profits(BEST_PRICE_FILE)
