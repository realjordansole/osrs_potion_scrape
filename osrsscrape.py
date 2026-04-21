import requests
import json

MAKE_REQUEST=False
ID_FILES='osrs_potion_prices.json'

def fetch_data(base_url, user_agent, headers=None):
    """
    Sends a GET request with a list of IDs and pretty prints the JSON response.

    :param base_url: API endpoint URL
    :param ids: List of IDs to send
    :param headers: Optional headers (dict)
    """
    try:
        response = requests.get(base_url, headers=headers)
        print(response)

        response.raise_for_status()  # raise error for bad status codes

        data = response.json()
        pretty_data = json.dumps(data, indent=4)
        print(pretty_data)
        with open("pythonresponse.json", "w") as file:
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
    filtered = list(filter(lambda entry: keyword in entry.get("examine", ""), json_arr))
    filtered_json = json.dumps(filtered, indent=4)
    
    return filtered_json



def append_to_json_id_file(new_entry):
        # 1. Read existing data
    with open(ID_FILES, 'r') as file:
        data = json.load(file)

    # 2. Append new entry (assuming the file contains a list)
    data.append(new_entry)

    # 3. Write updated data back to the file
    with open(ID_FILES, 'w') as file:
        json.dump(data, file, indent=4)

def format_new_entries(filter_data, item: str):
    entry = {item: []}
    new_json_to_add = json.dumps(entry)
    filtered_json_obj = json.loads(filter_data)
    print(json.dumps(filtered_json_obj, indent=4))
    for potion in filtered_json_obj:
        print(json.dumps(potion["examine"], indent=4 ))
        #print(potion[])

    return 


if __name__ == "__main__":
    mapping_url = " https://prices.runescape.wiki/api/v1/osrs/mapping"
    latest_url = " https://prices.runescape.wiki/api/v1/osrs/latest"
    user_agent="discord: RoachStomper | Obtaining Potion Prices"
    filename="pythonresponse.json"
    interest_list = ["super strength", "super attack","prayer potion" ]
    super_strength="super strength"
    super_attack="super attack"
    prayer="prayer potion"

    if MAKE_REQUEST:
        fetch_data(mapping_url, user_agent)
    json_resposne = read_json_file(filename)
    strength_filtered_json=filter_json(json_resposne, super_strength)
    super_attack_filtered_json=filter_json(json_resposne, super_attack)
    prayer_filtered_json=filter_json(json_resposne, prayer)
    format_new_entries(strength_filtered_json, super_strength)