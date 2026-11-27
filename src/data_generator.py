"""
data_generator.py - Generates medium and large synthetic datasets for testing and benchmarks.
"""

import json
import os
import random
import sys

# Ensure project root is in sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.models import Parcel

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")

HUBS = [
    "CYBER_HUB", "UDYOG_VIHAR", "IFFCO_CHOWK", "SECTOR_29",
    "GOLF_COURSE_ROAD", "RAJIV_CHOWK", "MEDANTA_MEDICITY",
    "SOHNA_ROAD", "KRMU_CAMPUS", "MANESAR_HUB"
]

def generate_parcels(count: int, prefix: str) -> list:
    random.seed(42 + count)
    parcels = []
    tiers = ["CRITICAL", "HIGH", "MEDIUM", "LOW"]
    names = [
        "Aarav", "Vivaan", "Aditya", "Vihaan", "Arjun", "Reyansh", "Muhammad", "Sai",
        "Ayaan", "Krishna", "Ishaan", "Shaurya", "Atharva", "Advik", "Pranav", "Advaith",
        "Aaryav", "Dhruv", "Kabir", "Ritvik", "Ananya", "Diya", "Gauri", "Ishita", "Meera",
        "Pooja", "Riya", "Sneha", "Tara", "Zoya", "Kavya", "Tanvi", "Saanvi", "Aarohi"
    ]

    for i in range(1, count + 1):
        tier = random.choices(tiers, weights=[0.12, 0.28, 0.40, 0.20])[0]
        deadline = round(random.choice([1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0]), 1)
        weight = random.choice([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 14, 16])
        val = random.randint(100, 2500)
        c_name = f"{random.choice(names)} {chr(65 + (i % 26))}."

        p = Parcel(
            parcel_id=f"{prefix}-{i:03d}",
            customer_name=c_name,
            destination=random.choice(HUBS),
            weight=weight,
            volume=random.randint(1, 4),
            priority_level=tier,
            deadline_hours=deadline,
            item_value=val
        )
        parcels.append(p.to_dict())
    return parcels

if __name__ == "__main__":
    os.makedirs(DATA_DIR, exist_ok=True)
    
    med = generate_parcels(50, "MED")
    with open(os.path.join(DATA_DIR, "medium_parcels.json"), "w") as f:
        json.dump(med, f, indent=2)
    print(f"Generated 50 parcels in medium_parcels.json")

    large = generate_parcels(200, "LRG")
    with open(os.path.join(DATA_DIR, "large_parcels.json"), "w") as f:
        json.dump(large, f, indent=2)
    print(f"Generated 200 parcels in large_parcels.json")
