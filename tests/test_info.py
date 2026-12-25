from great_tables import GT, info


def test_info_countries():
    table = info.info_countries()

    assert isinstance(table, GT)
    data = table._tbl_data.to_native()
    assert list(data.columns) == ["country_code", "country_name"]
    assert data["country_code"].is_unique
    assert data["country_code"].str.len().eq(2).all()
    assert "US" in data["country_code"].values


def test_info_currencies():
    table = info.info_currencies()

    assert isinstance(table, GT)
    data = table._tbl_data.to_native()
    assert list(data.columns) == [
        "currency_code",
        "currency_name",
        "currency_symbol",
    ]
    assert "USD" in data["currency_code"].values


def test_info_locales():
    table = info.info_locales()

    assert isinstance(table, GT)
    data = table._tbl_data.to_native()
    assert list(data.columns) == [
        "locale",
        "language",
        "territory",
        "script",
        "variant",
    ]
    assert "en_US" in data["locale"].values
