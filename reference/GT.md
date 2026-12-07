# GT

Create a **Great Tables** object.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/gt.py#L273-L765)

``` python
GT(
    data,
    rowname_col=None,
    groupname_col=None,
    auto_align=True,
    id=None,
    locale=None,
)
```

A DataFrame is made for working with data, and a table is made for reading it: with a title, labels that say what the columns hold, values formatted for people, and notes on where the data came from. The [GT()](../reference/GT.md#great_tables.GT) class creates the [GT](../reference/GT.md#great_tables.GT) object when provided with tabular data (a Polars or Pandas DataFrame, or a PyArrow Table; other types raise a `NotImplementedError`). Using this class is the first step in a typical **Great Tables** workflow. Once we have this object, we can take advantage of numerous methods to get the desired display table for publication.

Each method returns a new [GT](../reference/GT.md#great_tables.GT) object and leaves the one it's called on as it was, so the methods can be chained, as in `GT(df).tab_header(title="Sales").fmt_currency(columns="price")`, and a table can be the start of several others. The table is drawn as HTML when shown in a notebook, and [`as_raw_html()`](../reference/GT.as_raw_html.md#great_tables.GT.as_raw_html), [`as_latex()`](../reference/GT.as_latex.md#great_tables.GT.as_latex) and [`gtsave()`](../reference/GT.gtsave.md#great_tables.GT.gtsave) give it in other forms.

There are a few table structuring options we can consider at this stage. We can choose to create a table stub containing row labels through the use of the `rowname_col=` argument. Further to this, row groups can be created with the `groupname_col=` argument. Both arguments take the name of a column in the input table data. Typically, the data in the `groupname_col=` column will consist of categorical text whereas the data in the `rowname_col=` column will often contain unique labels (perhaps being unique across the entire table or unique only within the different row groups).

## Parameters

`data: Any`  
A DataFrame object.

`rowname_col: str | list[str] | None = None`  
The column name in the input `data=` table to use as row labels to be placed in the table stub. A list of column names creates a hierarchical stub, where the last column holds the row labels and the columns before it are outer levels (outermost first). Repeated values in the outer levels are merged across adjacent rows. A merged cell takes its row striping and any style (e.g., a [data_color()](../reference/GT.data_color.md#great_tables.GT.data_color) fill) from the first of the rows it spans.

`groupname_col: str | None = None`  
The column name in the input `data=` table to use as group labels for generation of row groups.

`auto_align: bool = True`  
Optionally have column data be aligned depending on the content contained in each column of the input `data=`.

`id: str | None = None`  
By default (with `None`) the table ID will be a random, ten-letter string as generated through internal use of the [random_id()](../reference/random_id.md#great_tables.random_id) function. A custom table ID can be used here by providing a string.

`locale: str | None = None`  
An optional locale identifier that can be set as the default locale for all functions that take a `locale` argument. Examples include `"en"` for English (United States) and `"fr"` for French (France).

## Returns

`GT`  
A GT object is returned.

## Examples

Let's use the [exibble](../reference/data.exibble.md#great_tables.data.exibble) dataset for the next few examples, we'll learn how to make simple output tables with the [GT()](../reference/GT.md#great_tables.GT) class. The most basic thing to do is to just use [GT()](../reference/GT.md#great_tables.GT) with the dataset as the input.

``` python
from great_tables import GT, exibble

GT(exibble)
```

| num | char | fctr | date | time | datetime | currency | row | group |
|----|----|----|----|----|----|----|----|----|
| 0.1111 | apricot | one | 2015-01-15 | 13:35 | 2018-01-01 02:22 | 49.95 | row_1 | grp_a |
| 2.222 | banana | two | 2015-02-15 | 14:40 | 2018-02-02 14:33 | 17.95 | row_2 | grp_a |
| 33.33 | coconut | three | 2015-03-15 | 15:45 | 2018-03-03 03:44 | 1.39 | row_3 | grp_a |
| 444.4 | durian | four | 2015-04-15 | 16:50 | 2018-04-04 15:55 | 65100.0 | row_4 | grp_a |
| 5550.0 | None | five | 2015-05-15 | 17:55 | 2018-05-05 04:00 | 1325.81 | row_5 | grp_b |
| None | fig | six | 2015-06-15 | None | 2018-06-06 16:11 | 13.255 | row_6 | grp_b |
| 777000.0 | grapefruit | seven | None | 19:10 | 2018-07-07 05:22 | None | row_7 | grp_b |
| 8880000.0 | honeydew | eight | 2015-08-15 | 20:20 | None | 0.44 | row_8 | grp_b |

This dataset has the `row` and `group` columns. The former contains unique values that are ideal for labeling rows, and this often happens in what is called the 'stub' (a reserved area that serves to label rows). With the [GT()](../reference/GT.md#great_tables.GT) class, we can immediately place the contents of the `row` column into the stub column. To do this, we use the `rowname_col=` argument with the appropriate column name.

``` python
from great_tables import GT, exibble

GT(exibble, rowname_col="row")
```

|  | num | char | fctr | date | time | datetime | currency | group |
|----|----|----|----|----|----|----|----|----|
| row_1 | 0.1111 | apricot | one | 2015-01-15 | 13:35 | 2018-01-01 02:22 | 49.95 | grp_a |
| row_2 | 2.222 | banana | two | 2015-02-15 | 14:40 | 2018-02-02 14:33 | 17.95 | grp_a |
| row_3 | 33.33 | coconut | three | 2015-03-15 | 15:45 | 2018-03-03 03:44 | 1.39 | grp_a |
| row_4 | 444.4 | durian | four | 2015-04-15 | 16:50 | 2018-04-04 15:55 | 65100.0 | grp_a |
| row_5 | 5550.0 | None | five | 2015-05-15 | 17:55 | 2018-05-05 04:00 | 1325.81 | grp_b |
| row_6 | None | fig | six | 2015-06-15 | None | 2018-06-06 16:11 | 13.255 | grp_b |
| row_7 | 777000.0 | grapefruit | seven | None | 19:10 | 2018-07-07 05:22 | None | grp_b |
| row_8 | 8880000.0 | honeydew | eight | 2015-08-15 | 20:20 | None | 0.44 | grp_b |

This sets up a table with a stub, the row labels are placed within the stub column, and a vertical dividing line has been placed on the right-hand side.

The `group` column contains categorical values that are ideal for grouping rows. We can use the `groupname_col=` argument to place these values into row groups.

``` python
from great_tables import GT, exibble

GT(exibble, rowname_col="row", groupname_col="group")
```

|       | num       | char       | fctr  | date       | time  | datetime         | currency |
|-------|-----------|------------|-------|------------|-------|------------------|----------|
| grp_a |           |            |       |            |       |                  |          |
| row_1 | 0.1111    | apricot    | one   | 2015-01-15 | 13:35 | 2018-01-01 02:22 | 49.95    |
| row_2 | 2.222     | banana     | two   | 2015-02-15 | 14:40 | 2018-02-02 14:33 | 17.95    |
| row_3 | 33.33     | coconut    | three | 2015-03-15 | 15:45 | 2018-03-03 03:44 | 1.39     |
| row_4 | 444.4     | durian     | four  | 2015-04-15 | 16:50 | 2018-04-04 15:55 | 65100.0  |
| grp_b |           |            |       |            |       |                  |          |
| row_5 | 5550.0    | None       | five  | 2015-05-15 | 17:55 | 2018-05-05 04:00 | 1325.81  |
| row_6 | None      | fig        | six   | 2015-06-15 | None  | 2018-06-06 16:11 | 13.255   |
| row_7 | 777000.0  | grapefruit | seven | None       | 19:10 | 2018-07-07 05:22 | None     |
| row_8 | 8880000.0 | honeydew   | eight | 2015-08-15 | 20:20 | None             | 0.44     |

By default, values in the body of a table (and their column labels) are automatically aligned. The alignment is governed by the types of values in a column. If you'd like to disable this form of auto-alignment, the `auto_align=False` option can be taken.

``` python
from great_tables import GT, exibble

GT(exibble, rowname_col="row", auto_align=False)
```

|  | num | char | fctr | date | time | datetime | currency | group |
|----|----|----|----|----|----|----|----|----|
| row_1 | 0.1111 | apricot | one | 2015-01-15 | 13:35 | 2018-01-01 02:22 | 49.95 | grp_a |
| row_2 | 2.222 | banana | two | 2015-02-15 | 14:40 | 2018-02-02 14:33 | 17.95 | grp_a |
| row_3 | 33.33 | coconut | three | 2015-03-15 | 15:45 | 2018-03-03 03:44 | 1.39 | grp_a |
| row_4 | 444.4 | durian | four | 2015-04-15 | 16:50 | 2018-04-04 15:55 | 65100.0 | grp_a |
| row_5 | 5550.0 | None | five | 2015-05-15 | 17:55 | 2018-05-05 04:00 | 1325.81 | grp_b |
| row_6 | None | fig | six | 2015-06-15 | None | 2018-06-06 16:11 | 13.255 | grp_b |
| row_7 | 777000.0 | grapefruit | seven | None | 19:10 | 2018-07-07 05:22 | None | grp_b |
| row_8 | 8880000.0 | honeydew | eight | 2015-08-15 | 20:20 | None | 0.44 | grp_b |

What you'll get from that is center-alignment of all table body values and all column labels. Note that row labels in the the stub are still left-aligned; and `auto_align=` has no effect on alignment within the table stub.

However which way you generate the initial table object, you can modify it with a huge variety of methods to further customize the presentation. Formatting body cells is commonly done with the family of formatting methods (e.g., [`fmt_number()`](../reference/GT.fmt_number.md#great_tables.GT.fmt_number), [`fmt_date()`](../reference/GT.fmt_date.md#great_tables.GT.fmt_date), etc.). The package supports formatting with internationalization ('i18n' features) and so locale-aware methods all come with a `locale=` argument. To avoid having to use that argument repeatedly, the [GT()](../reference/GT.md#great_tables.GT) class has its own `locale=` argument. Setting a locale in that will make it available globally. Here's an example of how that works in practice when setting `locale = "fr"` in [GT()](../reference/GT.md#great_tables.GT) prior to using formatting methods:

``` python
from great_tables import GT, exibble

(
    GT(exibble, rowname_col="row", locale="fr")
    .fmt_currency(columns="currency")
    .fmt_scientific(columns="num")
    .fmt_date(columns="date", date_style="day_month_year")
)
```

|  | num | char | fctr | date | time | datetime | currency | group |
|----|----|----|----|----|----|----|----|----|
| row_1 | 1,11 × 10⁻¹ | apricot | one | 15 janvier 2015 | 13:35 | 2018-01-01 02:22 | €49,95 | grp_a |
| row_2 | 2,22 | banana | two | 15 février 2015 | 14:40 | 2018-02-02 14:33 | €17,95 | grp_a |
| row_3 | 3,33 × 10¹ | coconut | three | 15 mars 2015 | 15:45 | 2018-03-03 03:44 | €1,39 | grp_a |
| row_4 | 4,44 × 10² | durian | four | 15 avril 2015 | 16:50 | 2018-04-04 15:55 | €65 100,00 | grp_a |
| row_5 | 5,55 × 10³ | None | five | 15 mai 2015 | 17:55 | 2018-05-05 04:00 | €1 325,81 | grp_b |
| row_6 | None | fig | six | 15 juin 2015 | None | 2018-06-06 16:11 | €13,26 | grp_b |
| row_7 | 7,77 × 10⁵ | grapefruit | seven | None | 19:10 | 2018-07-07 05:22 | None | grp_b |
| row_8 | 8,88 × 10⁶ | honeydew | eight | 15 août 2015 | 20:20 | None | €0,44 | grp_b |

In this example, the [`fmt_currency()`](../reference/GT.fmt_currency.md#great_tables.GT.fmt_currency), [`fmt_scientific()`](../reference/GT.fmt_scientific.md#great_tables.GT.fmt_scientific), and [`fmt_date()`](../reference/GT.fmt_date.md#great_tables.GT.fmt_date) methods understand that the locale for this table is `"fr"` (French), so the appropriate formatting for that locale is apparent in the `currency`, `num`, and `date` columns.
