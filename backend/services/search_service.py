import json
import os

# Path to plants.json
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JSON_FILE = os.path.join(BASE_DIR, "data", "plants.json")


def load_plants():
    """
    Load all plant data from plants.json
    """
    if not os.path.exists(JSON_FILE):
        raise FileNotFoundError(f"plants.json not found at {JSON_FILE}")

    with open(JSON_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def search_plant(name: str):
    """
    Search plant by name (case-insensitive)
    """
    plants = load_plants()

    name = name.strip().lower()

    for plant in plants:
        if plant["name"].strip().lower() == name:
            return plant

    return None


def get_all_plants():
    """
    Return all plants
    """
    return load_plants()