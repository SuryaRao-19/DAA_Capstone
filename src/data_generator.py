"""
data_generator.py - Generates dynamic and synthetic parcel datasets for testing,
live simulations, and benchmarks.
"""

import json
import os
import random
import sys
from typing import List, Optional

# Ensure project root is in sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.models import Parcel

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")

HUBS = [
    "CYBER_HUB", "UDYOG_VIHAR", "IFFCO_CHOWK", "SECTOR_29",
    "GOLF_COURSE_ROAD", "RAJIV_CHOWK", "MEDANTA_MEDICITY",
    "SOHNA_ROAD", "KRMU_CAMPUS", "MANESAR_HUB"
]

FIRST_NAMES = [
    "Aarav", "Vivaan", "Aditya", "Vihaan", "Arjun", "Reyansh", "Muhammad", "Sai",
    "Ayaan", "Krishna", "Ishaan", "Shaurya", "Atharva", "Advik", "Pranav", "Advaith",
    "Aaryav", "Dhruv", "Kabir", "Ritvik", "Ananya", "Diya", "Gauri", "Ishita", "Meera",
    "Pooja", "Riya", "Sneha", "Tara", "Zoya", "Kavya", "Tanvi", "Saanvi", "Aarohi"
]


def generate_parcel_objects(
    count: int,
    prefix: str = "DYN",
    seed: Optional[int] = None,
    hubs: Optional[List[str]] = None
) -> List[Parcel]:
    """
    Generates synthetic Parcel objects.
    When seed is None, uses OS entropy so every run produces a fresh dynamic batch.
    """
    rng = random.Random(seed)
    target_hubs = hubs if hubs else HUBS
    parcels: List[Parcel] = []
    tiers = ["CRITICAL", "HIGH", "MEDIUM", "LOW"]

    for i in range(1, count + 1):
        tier = rng.choices(tiers, weights=[0.14, 0.28, 0.38, 0.20])[0]
        if tier == "CRITICAL":
            deadline = round(rng.choice([0.5, 1.0, 1.5, 2.0]), 1)
        elif tier == "HIGH":
            deadline = round(rng.choice([1.5, 2.0, 2.5, 3.0, 4.0]), 1)
        else:
            deadline = round(rng.choice([3.0, 4.0, 5.0, 6.0, 8.0, 10.0]), 1)

        weight = rng.choice([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 14, 16])
        val = rng.randint(150, 2500)
        c_name = f"{rng.choice(FIRST_NAMES)} {chr(65 + rng.randint(0, 25))}."

        p = Parcel(
            parcel_id=f"{prefix}-{i:03d}",
            customer_name=c_name,
            destination=rng.choice(target_hubs),
            weight=weight,
            volume=rng.randint(1, 4),
            priority_level=tier,
            deadline_hours=deadline,
            item_value=val
        )
        parcels.append(p)
    return parcels


def generate_parcels(
    count: int,
    prefix: str = "DYN",
    seed: Optional[int] = None,
    hubs: Optional[List[str]] = None
) -> list:
    """Generates synthetic parcel dictionaries."""
    return [p.to_dict() for p in generate_parcel_objects(count, prefix=prefix, seed=seed, hubs=hubs)]


if __name__ == "__main__":
    os.makedirs(DATA_DIR, exist_ok=True)

    med = generate_parcels(50, "MED", seed=42 + 50)
    with open(os.path.join(DATA_DIR, "medium_parcels.json"), "w") as f:
        json.dump(med, f, indent=2)
    print("Generated 50 parcels in medium_parcels.json")

    large = generate_parcels(200, "LRG", seed=42 + 200)
    with open(os.path.join(DATA_DIR, "large_parcels.json"), "w") as f:
        json.dump(large, f, indent=2)
    print("Generated 200 parcels in large_parcels.json")
