import json
import os
import sys
from config.config import ID_FILES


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