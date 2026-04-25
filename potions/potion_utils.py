import json
from rich import print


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
            "costs":  f"1: {p1} 2: {p2} 3: {p3} 4: {p4}",
            "all_methods": {
                method: p4 - cost for method, cost in strategies.items()
            }
        }

    with open(output_file, 'w') as f:
        json.dump(result, f, indent=4)


        
def print_top_5_profits(profit_file):
    with open(profit_file, 'r') as f:
        data = json.load(f)

    # Sort by profit descending
    items = sorted(data.items(), key=lambda x: x[1].get("profit", 0), reverse=True)

    # Take top 5
    top_5 = items[:5]

    # Print cleanly
    for i, (potion, info) in enumerate(top_5, start=1):
        print(f"{i}. {potion}")
        print("   [bold yellow](Double Check With Flipping Utilities Plugin)[/bold yellow]")
        print(f"   [bold green]Profit: {info.get('profit', 0)}[/bold green]")
        print(f"   [bold red]Method: {info.get('best_method', 'N/A')}[/bold red]")
        print(f"   Cost to make: {info.get('cost_to_make', 'N/A')}")
        print(f"   [bold magenta]Cost per serving: {info.get('costs', 'N/A')}[/bold magenta]")
        print(f"   [bold magenta]4-dose price: {info.get('price_4_dose', 'N/A')}[/bold magenta]")
        print()