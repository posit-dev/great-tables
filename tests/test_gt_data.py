import pandas as pd
from great_tables import GT
from great_tables._gt_data import Boxhead, ColInfo, RowInfo, Stub


def test_stub_construct_df():
    stub = Stub.from_data(pd.DataFrame({"x": [8, 9]}))

    assert len(stub) == 2
    assert stub[0] == RowInfo(0)
    assert stub[1] == RowInfo(1)


def test_stub_construct_manual():
    stub = Stub.from_data(pd.DataFrame({"x": [8, 9]}))

    stub2 = Stub(stub.rows, stub.group_rows)
    assert stub2[0] == RowInfo(0)


def test_stub_construct_df_rowname():
    # TODO: remove groupname_col from here
    stub = Stub.from_data(
        pd.DataFrame({"x": [8, 9], "y": [1, 2]}), rowname_col="x", groupname_col=None
    )


def test_stub_order_groups():
    stub = Stub.from_data(pd.DataFrame({"g": ["b", "a", "b", "c"]}), groupname_col="g")
    assert stub.group_ids == ["b", "a", "c"]

    stub2 = stub.order_groups(["c", "a", "b"])
    assert stub2.group_ids == ["c", "a", "b"]

    indice_labels = [(ii, info.defaulted_label()) for ii, info in stub2.group_indices_map()]
    assert indice_labels == [(3, "c"), (1, "a"), (0, "b"), (2, "b")]


def test_boxhead_reorder():
    boxh = Boxhead([ColInfo("a"), ColInfo("b"), ColInfo("c")])
    new_boxh = boxh.reorder(["b", "a", "c"])

    assert new_boxh == Boxhead([ColInfo("b"), ColInfo("a"), ColInfo("c")])


def test_boxhead_default_alignments_with_unset_column_align():
    from great_tables._gt_data import ColInfoTypeEnum

    boxh = Boxhead(
        [
            ColInfo("s", type=ColInfoTypeEnum.stub),
            ColInfo("a"),
            ColInfo("b", column_align="right"),
            ColInfo("h", type=ColInfoTypeEnum.hidden),
        ]
    )

    assert boxh._get_default_alignments() == ["center", "right"]
    assert boxh._get_boxhead_get_alignment_by_var("a") == "center"
    assert boxh._get_boxhead_get_alignment_by_var("b") == "right"
    assert boxh._get_boxhead_get_alignment_by_var("s") == "center"


def test_google_font_imports_is_set():
    gt_table = GT(pd.DataFrame())
    from great_tables._helpers import GoogleFontImports

    assert isinstance(gt_table._google_font_imports, GoogleFontImports)


def test_gt_data_replace_invalid_key_raises():
    gt = GT(pd.DataFrame({"x": [1]}))
    data = gt._build_data("html")
    import pytest

    with pytest.raises(ValueError, match="Replacements not in data"):
        data._replace(_nonexistent_field=23)


def test_body_render_formats_later_format_wins():
    import polars as pl
    from great_tables._tbl_data import to_list

    df = pl.DataFrame({"x": [1.0, None, 3.0], "y": ["a", "b", "c"]})
    gt = (
        GT(df)
        .fmt_number("x", decimals=1)
        .fmt_number("x", decimals=3, rows=[2])
        .sub_missing("x", missing_text="--")
        .fmt(lambda s: s.upper(), columns="y", rows=[0, 1])
    )
    body = gt._render_formats("html")._body.body

    # `sub_missing()` skips the cells that aren't missing, which keep their formatted values
    assert to_list(body["x"]) == ["1.0", "--", "3.000"]
    assert to_list(body["y"]) == ["A", "B", "c"]
