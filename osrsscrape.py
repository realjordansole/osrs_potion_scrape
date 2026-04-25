import time
import os
from json_utils.json_file_utils import *
from json_utils.fetch_http_get_json import *
from potions.potion_utils import *
from config.config import *


if __name__ == "__main__":
    mapping_url = "https://prices.runescape.wiki/api/v1/osrs/mapping"
    latest_url = "https://prices.runescape.wiki/api/v1/osrs/latest"
    user_agent= "discord: RoachStomper | Obtaining Potion Prices"
    
    interest_list = ["Super strength", "Super attack", "Prayer potion", "Super combat", "Super energy",
                    "Super restore", "Superantipoison", "Divine magic potion", "Divine ranging potion", "Divine super combat potion",
                    "Divine super combat potion", "Divine super defence potion", "Ranging potion","Stamina potion", "Bastion potion"]

    # If need to grab new potion ids
    if not os.path.isfile(MAPPING_RESPONSE_FILE):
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
