"""Energy consumption tracker and three-tier electricity tariff calculator."""

import json
import math
from datetime import datetime

# Global state
meters = {}
RATES = {"tier1": 3.5, "tier2": 5.0, "tier3": 7.5}
SPIKE_LIMIT = 500
TIER1_LIMIT = 100
TIER2_LIMIT = 300


def validate_units(units):
    """Return units as a float, or raise ValueError if not a valid reading.

    A valid reading is a finite, non-negative number (booleans rejected).
    """
    if isinstance(units, bool) or not isinstance(units, (int, float)):
        raise ValueError(f"reading must be a number, got {units!r}")
    if not math.isfinite(units) or units < 0:
        raise ValueError(f"reading must be finite and non-negative: {units}")
    return float(units)


def parse_units(text):
    """Parse user-typed text into a validated reading; blank means 0."""
    text = text.strip()
    if not text:
        return 0.0
    try:
        value = float(text)
    except ValueError as exc:
        raise ValueError(f"not a number: {text!r}") from exc
    return validate_units(value)


def record_reading(meter_id, units, history=None):
    """Record a meter reading and update the cumulative usage total.

    Returns the history list with the new reading appended. Raises
    ValueError for negative or non-numeric readings.
    """
    units = validate_units(units)
    if history is None:
        history = []
    history.append((meter_id, units, datetime.now().isoformat()))
    meters[meter_id] = meters.get(meter_id, 0) + units
    return history


def compute_bill(meter_id, tier_rates):
    """Compute the tiered bill amount for a meter.

    tier_rates is a sequence of three per-unit rates. Raises KeyError
    if the meter has no readings.
    """
    if len(tier_rates) != 3:
        raise ValueError("tier_rates must contain exactly three rates")
    units = meters[meter_id]
    tier2_width = TIER2_LIMIT - TIER1_LIMIT
    if units <= TIER1_LIMIT:
        return units * tier_rates[0]
    if units <= TIER2_LIMIT:
        return (TIER1_LIMIT * tier_rates[0]
                + (units - TIER1_LIMIT) * tier_rates[1])
    return (
        TIER1_LIMIT * tier_rates[0]
        + tier2_width * tier_rates[1]
        + (units - TIER2_LIMIT) * tier_rates[2]
    )


def raise_rates(percent):
    """Increase all tier rates by a percentage, in place."""
    if percent <= -100:
        raise ValueError("percent must be greater than -100")
    for tier in RATES:
        RATES[tier] = round(RATES[tier] * (1 + percent / 100), 4)


def flag_spikes():
    """Return a list of meter ids whose usage exceeds the spike limit."""
    return [meter_id for meter_id, units in meters.items()
            if units > SPIKE_LIMIT]


def load_meter_data(file="meters.json"):
    """Load meter data from a JSON file into the global meters dict.

    Returns True on success. On a missing or invalid file the current
    data is left untouched and False is returned.
    """
    try:
        with open(file, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict):
            raise ValueError("meter file must contain a JSON object")
        cleaned = {str(k): validate_units(v) for k, v in data.items()}
    except (OSError, ValueError) as exc:
        print(f"Could not load {file}: {exc}")
        return False
    meters.clear()
    meters.update(cleaned)
    return True


def save_meter_data(file="meters.json"):
    """Save the current meter data to a JSON file."""
    with open(file, "w", encoding="utf-8") as f:
        json.dump(meters, f, indent=2)


def main():
    """Run a sample billing workflow."""
    history = record_reading("M-01", 120)
    record_reading("M-02", 640, history)
    try:
        record_reading("M-03", -50, history)
    except ValueError as exc:
        print(f"Rejected reading for M-03: {exc}")
    print("Readings stored so far:", len(history))
    raise_rates(10)
    rates = [RATES["tier1"], RATES["tier2"], RATES["tier3"]]
    for meter_id in meters:
        print(f"Bill {meter_id}: {compute_bill(meter_id, rates):.2f}")
    print("Spikes:", flag_spikes())
    text = input("Extra units for M-01 (Enter for 0): ")
    try:
        extra_units = parse_units(text)
    except ValueError as exc:
        print(f"Ignoring invalid input ({exc}); using 0.")
        extra_units = 0.0
    record_reading("M-01", extra_units, history)
    save_meter_data()
    load_meter_data()
    print(f"Bill M-01 after reload: {compute_bill('M-01', rates):.2f}")


if __name__ == "__main__":
    main()
