import pandas as pd
import polars as pl
import pytest

from great_tables import data


_DATASET_NAMES = [
    "countrypops",
    "sza",
    "gtcars",
    "sp500",
    "pizzaplace",
    "exibble",
    "towny",
    "peeps",
    "films",
    "metro",
    "gibraltar",
    "constants",
    "illness",
    "reactions",
    "photolysis",
    "nuclides",
]


@pytest.mark.parametrize("name", _DATASET_NAMES)
def test_datasets(name: str):
    df = getattr(data, name)
    assert isinstance(df, pd.DataFrame)


@pytest.mark.parametrize("name", _DATASET_NAMES)
def test_datasets_pd_namespace(name: str):
    df = getattr(data.pd, name)
    assert isinstance(df, pd.DataFrame)
    assert df.shape[0] > 0


@pytest.mark.parametrize("name", _DATASET_NAMES)
def test_datasets_pl_namespace(name: str):
    df = getattr(data.pl, name)
    assert isinstance(df, pl.DataFrame)
    assert df.shape[0] > 0


@pytest.mark.parametrize("name", _DATASET_NAMES)
def test_datasets_pd_pl_same_shape(name: str):
    pd_df = getattr(data.pd, name)
    pl_df = getattr(data.pl, name)
    assert pd_df.shape == pl_df.shape


@pytest.mark.parametrize("name", _DATASET_NAMES)
def test_datasets_pd_pl_same_missing_values(name: str):
    # (Namibia's country code, "NA", isn't missing)
    pd_df = getattr(data.pd, name)
    pl_df = getattr(data.pl, name)
    pd_missing = {col: pd_df[col].isna().to_list() for col in pd_df.columns}
    pl_missing = {col: pl_df[col].is_null().to_list() for col in pl_df.columns}
    assert pd_missing == pl_missing


@pytest.mark.parametrize("name", _DATASET_NAMES)
def test_dataset_docs_give_its_shape(name: str):
    import re

    doc = getattr(data, name).__doc__
    ((nrows, ncols),) = re.findall(r"This is a dataset with ([\d,]+) rows and (\d+) columns\.", doc)
    shape = (int(nrows.replace(",", "")), int(ncols))
    assert getattr(data.pd, name).shape == shape
    assert getattr(data.pl, name).shape == shape


def test_sp500_has_one_row_a_day_newest_first():
    for dates in (data.pd.sp500["date"].to_list(), data.pl.sp500["date"].to_list()):
        assert dates == sorted(set(dates), reverse=True)
        assert (dates[-1], dates[0]) == ("1950-01-03", "2025-12-31")


def test_metro_stations_are_in_ile_de_france():
    for df in (data.pd.metro, data.pl.metro):
        assert len(set(df["name"])) == len(df)
        assert df["latitude"].min() > 48.6 and df["latitude"].max() < 49.0
        assert df["longitude"].min() > 2.1 and df["longitude"].max() < 2.6


def test_countrypops_has_every_year_for_each_country():
    for df in (data.pd.countrypops, data.pl.countrypops):
        rows = set(zip(df["country_code_3"].to_list(), df["year"].to_list()))
        assert len(rows) == len(df) == 215 * 66
        assert (min(df["year"]), max(df["year"])) == (1960, 2025)


def test_countrypops_keeps_namibias_code():
    for df in (data.countrypops, data.pd.countrypops):
        namibia = df[df["country_name"] == "Namibia"]
        assert set(namibia["country_code_2"]) == {"NA"}


def test_pd_namespace_caches_results():
    df1 = data.pd.exibble
    df2 = data.pd.exibble
    assert df1 is df2


def test_pl_namespace_caches_results():
    df1 = data.pl.exibble
    df2 = data.pl.exibble
    assert df1 is df2


def test_pd_namespace_invalid_dataset():
    with pytest.raises(AttributeError, match="not found"):
        data.pd.nonexistent_dataset


def test_pl_namespace_invalid_dataset():
    with pytest.raises(AttributeError, match="not found"):
        data.pl.nonexistent_dataset


def test_namespace_dir():
    pd_datasets = dir(data.pd)
    pl_datasets = dir(data.pl)
    assert pd_datasets == pl_datasets
    for name in _DATASET_NAMES:
        assert name in pd_datasets


def test_pd_namespace_private_attr_raises():
    """Accessing a private attribute (starts with _) raises AttributeError."""
    with pytest.raises(AttributeError):
        data.pd._private_attr


def test_pl_namespace_private_attr_raises():
    """Accessing a private attribute (starts with _) raises AttributeError."""
    with pytest.raises(AttributeError):
        data.pl._private_attr


def test_all_lists_official_datasets_and_load_dataset():
    from typing import get_args

    from great_tables.data import _DatasetNames

    # `__all__` is a literal list (for static tools), so check it against `load_dataset()`'s names
    assert data.__all__ == [*get_args(_DatasetNames), "load_dataset"]
    assert all(hasattr(data, name) for name in data.__all__)


def test_star_import_keeps_pandas_and_polars_aliases():
    # `from great_tables.data import *` mustn't replace `pd` / `pl` with the backend namespaces
    namespace = {"pd": pd, "pl": pl}
    exec("from great_tables.data import *", namespace)

    assert namespace["pd"] is pd
    assert namespace["pl"] is pl
    assert set(data.__all__) <= set(namespace)
    assert "islands" not in namespace and "airquality" not in namespace


@pytest.mark.parametrize("name,shape", [("islands", (48, 2)), ("airquality", (153, 6))])
def test_deprecated_datasets_warn(name: str, shape: tuple[int, int]):
    # `islands` and `airquality` aren't gt datasets, so they're deprecated (but still load)
    with pytest.warns(FutureWarning, match=f"The `{name}` dataset is deprecated"):
        assert getattr(data, name).shape == shape

    with pytest.warns(FutureWarning, match=f"The `{name}` dataset is deprecated"):
        assert getattr(data.pd, name).shape == shape

    with pytest.warns(FutureWarning, match=f"The `{name}` dataset is deprecated"):
        assert getattr(data.pl, name).shape == shape


def test_deprecated_dataset_from_import_warns_once():
    import warnings

    with warnings.catch_warnings(record=True) as record:
        warnings.simplefilter("always")
        exec("from great_tables.data import islands", {})

    assert [str(w.message)[:31] for w in record] == ["The `islands` dataset is deprec"]


def test_official_datasets_and_star_import_dont_warn():
    import warnings

    with warnings.catch_warnings():
        warnings.simplefilter("error")
        exec("from great_tables.data import *", {})
        _ = data.exibble, data.pl.gtcars


def test_unknown_attribute_raises():
    with pytest.raises(AttributeError, match="has no attribute 'nope'"):
        data.nope


@pytest.mark.parametrize("name", _DATASET_NAMES)
def test_dataset_preview_is_a_whole_gti_table(name: str):
    # (Each dataset's page shows all of it as a `GTI` table, in its docstring's preview: every
    # column can be filtered, and a narrow page scrolls it rather than stacking it)
    import ast
    import json
    import re
    import warnings
    from typing import Any

    from great_tables import GTI
    from great_tables._gti._render import GTISizeWarning
    from great_tables._gti._spec import build_spec

    doc = getattr(data, name).__doc__
    preview = doc[doc.index("\nPreview\n-------\n") :]
    (code,) = re.findall(r"```\{python\}\n(.*?)```", preview, re.S)
    *setup, last = ast.parse(code).body
    assert isinstance(last, ast.Expr)
    namespace: dict[str, Any] = {}
    exec(compile(ast.Module(body=setup, type_ignores=[]), "<preview>", "exec"), namespace)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        gti = eval(compile(ast.Expression(body=last.value), "<preview>", "eval"), namespace)
        html = gti._repr_html_()

    # (Quarto fails on a cell's output of more than about 120,000 lines, with "Maximum call stack
    # size exceeded", as it spreads the lines into the arguments of a call)
    assert html.count("\n") < 110_000

    # (A table big enough to warn of its size has the warning kept off the page, by its cell's
    # `warning: false` option, and it's the only warning)
    options = re.findall(r"^#\| (.*)$", code, re.M)
    assert all(w.category is GTISizeWarning for w in caught)
    assert bool(caught) == ("warning: false" in options)

    # (The page shows the table, of a Polars DataFrame, but not the code that makes it)
    assert "echo: false" in options
    assert isinstance(gti, GTI)
    assert isinstance(gti._tbl_data, pl.DataFrame)
    assert gti._interactive.responsive == "scroll"
    shown = gti._tbl_data
    columns = {f["column"] for f in build_spec(gti._build_data(context="html"))["filters"]}
    assert columns == set(shown.columns)

    # (The preview says it's the whole dataset, and that a large table can be slow to load: one
    # with many cells in its HTML, as the rows past the first page of a table of more than
    # `MAX_ROWS` rows are data, which cost far less)
    assert len(shown) == len(getattr(data, name))
    prose = " ".join(preview.split())
    assert "the dataset as an interactive table" in prose
    rows = re.search(r'<script type="application/json" data-gti-rows>(.*?)</script>', html, re.S)
    data_rows = 0 if rows is None else sum(json.loads(rows.group(1))["rows"][1::2])
    ncells = (len(shown) - data_rows) * len(shown.columns)
    large = f"It's a large table ({len(shown):,} rows of {len(shown.columns)} columns)"
    assert (large in prose) == (ncells > 16_000)
