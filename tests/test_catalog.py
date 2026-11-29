from semantic_motion.resale.catalog import example_record, validate_product_record

def test_example_catalog_record_is_valid():
    record = validate_product_record(example_record())
    assert record.sales_region == "USA"
    assert record.listing_status == "draft"
