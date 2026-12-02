from decimal import Decimal

import pytest

from semantic_motion.procurement.cart import (
    add_to_cart, cart_lines, cart_totals, prototype_cart,
    remove_from_cart, supplier_order_markdown,
)


def test_default_prototype_cart_has_expected_items_and_budget():
    cart = prototype_cart()
    totals = cart_totals(cart)
    assert len(cart_lines(cart)) == 6
    assert totals["subtotal"] == Decimal("166.21")
    assert totals["projected_before_tax_shipping"] == Decimal("206.21")
    assert totals["within_budget"] is True


def test_add_item_increments_existing_line():
    cart = add_to_cart(prototype_cart(), "sts3215", 2)
    line = next(line for line in cart if line["item_id"] == "sts3215")
    assert line["quantity"] == 3


def test_cart_rejects_unknown_items_and_invalid_quantities():
    with pytest.raises(ValueError, match="Unknown"):
        add_to_cart([], "unrecognized")
    with pytest.raises(ValueError, match="between 1 and 20"):
        add_to_cart([], "sts3215", 0)


def test_remove_item_and_prepare_supplier_order():
    cart = remove_from_cart(prototype_cart(), "dc_contactor")
    assert all(line["item_id"] != "dc_contactor" for line in cart)
    order = supplier_order_markdown(cart)
    assert "NOT SUBMITTED" in order
    assert "DFRobot" in order
    assert "tax and shipping" in order


def test_budget_warning_is_reported():
    cart = add_to_cart([], "sts3215", 20)
    result = supplier_order_markdown(cart, budget=Decimal("100.00"))
    assert "BUDGET WARNING" in result
