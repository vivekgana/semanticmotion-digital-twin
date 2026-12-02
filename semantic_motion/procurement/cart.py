"""Pure functions for a session-scoped hardware procurement cart."""
from collections import defaultdict
from decimal import Decimal
from typing import Iterable

from semantic_motion.procurement.catalog import (
    BENCH_MATERIALS_RESERVE_USD,
    PROCUREMENT_BUDGET_USD,
    get_catalog_item,
)


def normalize_cart(cart: Iterable[dict] | None) -> list[dict]:
    normalized = []
    for line in cart or []:
        item_id = str(line.get("item_id", ""))
        quantity = int(line.get("quantity", 0))
        if quantity < 1 or quantity > 20:
            raise ValueError("Each cart quantity must be between 1 and 20.")
        get_catalog_item(item_id)
        normalized.append({"item_id": item_id, "quantity": quantity})
    return normalized


def add_to_cart(cart: Iterable[dict] | None, item_id: str, quantity: int = 1) -> list[dict]:
    quantity = int(quantity)
    if quantity < 1 or quantity > 20:
        raise ValueError("Quantity must be between 1 and 20.")
    get_catalog_item(item_id)
    updated = normalize_cart(cart)
    for line in updated:
        if line["item_id"] == item_id:
            line["quantity"] += quantity
            if line["quantity"] > 20:
                raise ValueError("Maximum quantity per item is 20.")
            return updated
    updated.append({"item_id": item_id, "quantity": quantity})
    return updated


def remove_from_cart(cart: Iterable[dict] | None, item_id: str) -> list[dict]:
    get_catalog_item(item_id)
    return [
        line for line in normalize_cart(cart)
        if line["item_id"] != item_id
    ]


def prototype_cart() -> list[dict]:
    from semantic_motion.procurement.catalog import DEFAULT_PROTOTYPE_QUANTITIES
    return [
        {"item_id": item_id, "quantity": quantity}
        for item_id, quantity in DEFAULT_PROTOTYPE_QUANTITIES.items()
    ]


def cart_lines(cart: Iterable[dict] | None) -> list[dict]:
    lines = []
    for line in normalize_cart(cart):
        item = get_catalog_item(line["item_id"])
        subtotal = item["unit_price"] * line["quantity"]
        lines.append({
            **item,
            "quantity": line["quantity"],
            "subtotal": subtotal,
        })
    return lines


def cart_totals(cart: Iterable[dict] | None, budget: Decimal = PROCUREMENT_BUDGET_USD) -> dict:
    lines = cart_lines(cart)
    subtotal = sum((line["subtotal"] for line in lines), Decimal("0.00"))
    projected = subtotal + BENCH_MATERIALS_RESERVE_USD
    return {
        "line_count": len(lines),
        "subtotal": subtotal,
        "materials_reserve": BENCH_MATERIALS_RESERVE_USD,
        "projected_before_tax_shipping": projected,
        "budget": Decimal(str(budget)),
        "within_budget": projected <= Decimal(str(budget)),
        "remaining": Decimal(str(budget)) - projected,
    }


def supplier_order_markdown(cart: Iterable[dict] | None, budget: Decimal = PROCUREMENT_BUDGET_USD) -> str:
    lines = cart_lines(cart)
    if not lines:
        return "The shopping cart is empty. Add hardware before preparing supplier orders."

    totals = cart_totals(cart, budget)
    suppliers: dict[str, list[dict]] = defaultdict(list)
    for line in lines:
        suppliers[line["supplier"]].append(line)

    sections = [
        "## Supplier order pack — ready for review",
        "**Status: NOT SUBMITTED.** This cart does not place orders, authorize payment, "
        "or reserve supplier inventory.",
        "",
        f"- Hardware subtotal: ${totals['subtotal']:.2f}",
        f"- Bench wiring / fuse / bracket reserve: ${totals['materials_reserve']:.2f}",
        f"- Projected before tax and shipping: ${totals['projected_before_tax_shipping']:.2f}",
        f"- Budget: ${totals['budget']:.2f}",
        f"- Remaining: ${totals['remaining']:.2f}",
        "",
        "### Supplier checkouts",
    ]
    for supplier, supplier_lines in sorted(suppliers.items()):
        sections.append(f"**{supplier}**")
        for line in supplier_lines:
            sections.append(
                f"- [{line['name']}]({line['url']}) — "
                f"SKU {line['sku']}; qty {line['quantity']}; "
                f"${line['unit_price']:.2f} each; ${line['subtotal']:.2f} line total. "
                f"{line['availability']}. {line['note']}"
            )
        sections.append("")

    sections.extend([
        "### Before submitting",
        "- Confirm exact SKU, stock, shipping, sales tax and delivery address at each retailer.",
        "- Confirm the contactor is the 12V-coil version and has a documented DC interrupt rating.",
        "- The E-stop mushroom button is a control-loop component; it must release a correctly rated "
        "DC contactor that disconnects servo power independently of software.",
        "- The 12V / 6.2A supply is for the single-servo bench only, not the six-axis arm.",
        "- Do not power or move the servo until the bench is clamped, guarded and the E-stop is tested.",
        "",
        "GatePay Merchant MCP is not used for retail checkout. It cannot create these supplier orders.",
    ])
    if not totals["within_budget"]:
        sections.insert(2, "**BUDGET WARNING: projected cart exceeds the selected limit.**")
    return "\n".join(sections)
