from semantic_motion.resale.catalog import example_record, validate_product_record


def test_example_catalog_record_is_valid():
    record = validate_product_record(example_record())
    assert record.sales_region == "USA"
    assert record.listing_status == "draft"


def test_invalid_category_is_rejected():
    record = example_record()
    record["category"] = "unknown"
    try:
        validate_product_record(record)
    except ValueError as exc:
        assert "category must be one of" in str(exc)
    else:
        raise AssertionError("Invalid category was accepted.")
