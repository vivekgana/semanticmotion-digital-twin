"""Curated, first-joint prototype purchasing catalog.

Prices and availability are snapshots, not guaranteed checkout quotations.
Supplier checkout controls shipping, tax and final availability.
"""
from copy import deepcopy
from decimal import Decimal

CATALOG = {
    "sts3215": {
        "id": "sts3215",
        "name": "DFRobot ST3215 12V serial-bus servo (30 kg·cm stall)",
        "sku": "SER0070",
        "supplier": "DFRobot",
        "unit_price": Decimal("19.90"),
        "availability": "Listed in stock",
        "url": "https://www.dfrobot.com/product-2962.html",
        "phase": "single-joint prototype",
        "note": "12V, 1:345, half-duplex TTL; verify servo ID/protocol and mount geometry before powering.",
    },
    "dri0057": {
        "id": "dri0057",
        "name": "DFRobot DRI0057 serial-bus servo driver",
        "sku": "DRI0057",
        "supplier": "DFRobot",
        "unit_price": Decimal("5.00"),
        "availability": "Listed in stock",
        "url": "https://www.dfrobot.com/product-3002.html",
        "phase": "single-joint prototype",
        "note": "ST/SC serial bus; 9–12.6V input; check board revision and UART electrical levels.",
    },
    "esp32s3": {
        "id": "esp32s3",
        "name": "ESP32-S3 DevKit N16R8-M",
        "sku": "ESP32-S3-DEV-KIT-N16R8-M",
        "supplier": "Geekworm",
        "unit_price": Decimal("16.00"),
        "availability": "Listed in stock",
        "url": "https://geekworm.com/products/esp32-s3-dev-kit-n16r8-m",
        "phase": "single-joint prototype",
        "note": "Local embedded controller; keep the servo supply separate from the MCU power input.",
    },
    "psu_12v_75w": {
        "id": "psu_12v_75w",
        "name": "AutomationDirect PSA-12-75 12V / 6.2A power supply",
        "sku": "PSA-12-75",
        "supplier": "AutomationDirect",
        "unit_price": Decimal("26.00"),
        "availability": "Listed in stock; verify at checkout",
        "url": "https://www.automationdirect.com/adc/shopping/catalog/power_products_%28electrical%29/dc_power_supplies/din_rail_mount/psa-12-75",
        "phase": "single-joint prototype",
        "note": "One-servo bench supply only. Do not use for six servos; 12V output is within DRI0057 input range.",
    },
    "psu_12v_240w": {
        "id": "psu_12v_240w",
        "name": "AutomationDirect PSA-12-240 12V / 20A power supply (six-axis upgrade)",
        "sku": "PSA-12-240",
        "supplier": "AutomationDirect",
        "unit_price": Decimal("60.00"),
        "availability": "Listed in stock; verify at checkout",
        "url": "https://www.automationdirect.com/adc/shopping/catalog/power_products_%28electrical%29/dc_power_supplies/din_rail_mount/psa-12-240",
        "phase": "six-axis expansion",
        "note": "Future six-axis power candidate only. Measure simultaneous servo load and verify derating, distribution, fusing and thermal limits before using.",
    },
    "estop": {
        "id": "estop",
        "name": "Latching E-stop mushroom switch with NC auxiliary contact",
        "sku": "SW-EMERG-LED-12V",
        "supplier": "Abra Electronics",
        "unit_price": Decimal("12.08"),
        "availability": "Listed in stock; verify at checkout",
        "url": "https://abra-electronics.com/electromechanical/switches/emergency-switches/emergency-stop-push-button-switch-w-led-12v.html",
        "phase": "single-joint prototype",
        "note": "Use NC contact only in the contactor control loop; do not assume this switch itself safely interrupts servo DC power.",
    },
    "dc_contactor": {
        "id": "dc_contactor",
        "name": "ATO 30A DC contactor, 12V coil (select coil variant)",
        "sku": "ATO-DCCON-HV30",
        "supplier": "ATO",
        "unit_price": Decimal("87.23"),
        "availability": "Listed; confirm selected coil and DC ratings",
        "url": "https://www.ato.com/dc-contactors?viewmode=grid",
        "phase": "single-joint prototype",
        "note": "Select 12V coil and verify the manufacturer's 12V DC interrupt rating before use. This is not a safety-rated relay system.",
    },
}

DEFAULT_PROTOTYPE_QUANTITIES = {
    "sts3215": 1,
    "dri0057": 1,
    "esp32s3": 1,
    "psu_12v_75w": 1,
    "estop": 1,
    "dc_contactor": 1,
}

PROCUREMENT_BUDGET_USD = Decimal("600.00")
BENCH_MATERIALS_RESERVE_USD = Decimal("40.00")


def get_catalog_item(item_id: str) -> dict:
    try:
        return deepcopy(CATALOG[item_id])
    except KeyError as exc:
        raise ValueError(f"Unknown hardware catalog item: {item_id}") from exc


def dropdown_choices() -> list[tuple[str, str]]:
    return [
        (
            f"{item['name']} — ${item['unit_price']:.2f} ({item['supplier']})",
            item_id,
        )
        for item_id, item in CATALOG.items()
    ]
