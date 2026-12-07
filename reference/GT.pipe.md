# GT.pipe()

Provide a structured way to chain a function for a GT object.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_pipe.py#L14-L125)

``` python
GT.pipe(
    func,
    *args,
    **kwargs,
)
```

A table is usually built as a chain of methods, one step after another. Some steps, though, are your own: a house style that every table gets, or a loop that styles several columns in turn. Written as a function that takes a table and returns one, such a step would have to wrap the whole chain, as `func(GT(df).fmt_number(...), ...)`, which reads inside out.

The [pipe()](../reference/GT.pipe.md#great_tables.GT.pipe) method puts a function in the chain. `gt_tbl.pipe(func, *args, **kwargs)` is the same as `func(gt_tbl, *args, **kwargs)`, so the function gets the table as its first argument, along with any other arguments given to [pipe()](../reference/GT.pipe.md#great_tables.GT.pipe), and the table that it returns goes on to the next step. The same function can then be reused for many tables, as a step of each one's chain.

The function should return a GT object, since that's what the next step of the chain works on. Building it from the methods of the table it gets (which each return a new table) leaves that table as it was. The User Guide has more on writing such functions in [Writing an Add-on Function](../user-guide/extensions.md#writing-an-add-on-function).

## Parameters

`func: Callable[Concatenate[GT, P], GT]`  
A function that receives a GT object along with optional positional and keyword arguments, returning a GT object.

`*args: P.args`  
Optional positional arguments to be passed to the function.

`**kwargs: P.kwargs`  
Optional keyword arguments to be passed to the function.

## Returns

`GT`  
The GT object that `func` returns.

## Examples

Let's use the `name`, `land_area_km2`, and `density_2021` columns of the [towny](../reference/data.towny.md#great_tables.data.towny) dataset to create a table. First, we'll demonstrate using two consecutive calls to the `.tab_style()` method to highlight the maximum value of the `land_area_km2` column with `"lightgray"` and the maximum value of the `density_2021` column with `"lightblue"`.

``` python
import polars as pl
from great_tables import GT, data, loc, style

towny_mini = data.pl.towny.head(10)

(
    GT(
        towny_mini[["name", "land_area_km2", "density_2021"]],
        rowname_col="name",
    )
    .tab_style(
        style=style.fill(color="lightgray"),
        locations=loc.body(
            columns="land_area_km2",
            rows=pl.col("land_area_km2").eq(pl.col("land_area_km2").max()),
        ),
    )
    .tab_style(
        style=style.fill(color="lightblue"),
        locations=loc.body(
            columns="density_2021",
            rows=pl.col("density_2021").eq(pl.col("density_2021").max()),
        ),
    )
)
```

|                        | land_area_km2 | density_2021 |
|------------------------|---------------|--------------|
| Addington Highlands    | 1293.99       | 1.96         |
| Adelaide Metcalfe      | 331.11        | 9.09         |
| Adjala-Tosorontio      | 371.53        | 29.58        |
| Admaston/Bromley       | 519.59        | 5.76         |
| Ajax                   | 66.64         | 1900.75      |
| Alberton               | 116.6         | 8.18         |
| Alfred and Plantagenet | 391.79        | 25.39        |
| Algonquin Highlands    | 999.69        | 2.59         |
| Alnwick/Haldimand      | 398.25        | 18.76        |
| Amaranth               | 265.02        | 16.33        |

Next, we'll demonstrate how to achieve the same result using the `.pipe()` method to programmatically style each column.

``` python
columns = ["land_area_km2", "density_2021"]
colors = ["lightgray", "lightblue"]


def tbl_style(gtbl: GT, columns: list[str], colors: list[str]) -> GT:
    for column, color in zip(columns, colors):
        gtbl = gtbl.tab_style(
            style=style.fill(color=color),
            locations=loc.body(columns=column, rows=pl.col(column).eq(pl.col(column).max())),
        )
    return gtbl


(
    GT(
        towny_mini[["name", "land_area_km2", "density_2021"]],
        rowname_col="name",
    ).pipe(tbl_style, columns, colors)
)
```

|                        | land_area_km2 | density_2021 |
|------------------------|---------------|--------------|
| Addington Highlands    | 1293.99       | 1.96         |
| Adelaide Metcalfe      | 331.11        | 9.09         |
| Adjala-Tosorontio      | 371.53        | 29.58        |
| Admaston/Bromley       | 519.59        | 5.76         |
| Ajax                   | 66.64         | 1900.75      |
| Alberton               | 116.6         | 8.18         |
| Alfred and Plantagenet | 391.79        | 25.39        |
| Algonquin Highlands    | 999.69        | 2.59         |
| Alnwick/Haldimand      | 398.25        | 18.76        |
| Amaranth               | 265.02        | 16.33        |

Keyword arguments are passed on too, and [pipe()](../reference/GT.pipe.md#great_tables.GT.pipe) can be used anywhere in a chain. Here a function that takes a `decimals=` argument formats the table's numeric columns before a header is added.

``` python
def fmt_numeric(gtbl: GT, decimals: int = 1) -> GT:
    return gtbl.fmt_number(columns=["land_area_km2", "density_2021"], decimals=decimals)


(
    GT(towny_mini[["name", "land_area_km2", "density_2021"]], rowname_col="name")
    .pipe(fmt_numeric, decimals=0)
    .tab_header(title="Land area and density of ten Ontario municipalities")
)
```

| Land area and density of ten Ontario municipalities |  |  |
|----|----|----|
|  | land_area_km2 | density_2021 |
| Addington Highlands | 1,294 | 2 |
| Adelaide Metcalfe | 331 | 9 |
| Adjala-Tosorontio | 372 | 30 |
| Admaston/Bromley | 520 | 6 |
| Ajax | 67 | 1,901 |
| Alberton | 117 | 8 |
| Alfred and Plantagenet | 392 | 25 |
| Algonquin Highlands | 1,000 | 3 |
| Alnwick/Haldimand | 398 | 19 |
| Amaranth | 265 | 16 |
