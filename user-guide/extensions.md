# Extending Great Tables

The **Great Tables** package boasts a diverse range of methods for creating beautiful tables. With
no shortage of tools, styles, formats and themes, you can produce a very wide range of tables. If
you haven't yet, head over to the [examples gallery](../examples/index.md) for a flavor of the
variety that is possible.

But what happens when there's something you want to add to your table, and it's not directly
supported by **Great Tables**? Let's say you have a very specific use case for your great table, so
it's not necessarily broad enough to contribute to the package. Or maybe it *is* generalizable, but
implementing it is beyond the scope of your current project. Not every feature fits neatly into a
pull request.

[**gt-extras**](https://posit-dev.github.io/gt-extras/) is a great case study in this, filling your
table desires that aren't supported by **Great Tables** directly.

This reflects a deliberate design philosophy: **Great Tables** aims to cover the most common
table-building needs out of the box, but every domain has specialized requirements. The extension
points ([fmt()](../reference/GT.fmt.md#great_tables.GT.fmt), [as\_raw\_html()](../reference/GT.as_raw_html.md#great_tables.GT.as_raw_html), [tab\_style()](../reference/GT.tab_style.md#great_tables.GT.tab_style), and others) are intentionally designed to be
composable, so you can build domain-specific additions without forking the package. Whether you are
adding custom visualizations, specialized formatting, or entirely new layout patterns, the same
building blocks that power the built-in methods are available to you.

# Writing an Add-on Function

When adding to **Great Tables**, you have three main approaches: *wrapping*, what we might call
*composing*, and *extending*. Each takes a different angle on how to build upon the existing
functionality:

* **Wrapping** is when you simplify existing functionality by bundling common parameter
  combinations. It doesn't add new capabilities, but instead makes specific or complex styling tasks
  more accessible.
* **Composing** is when you combine multiple methods into a single function, allowing you to build
  more complex table logic or reusable patterns.
* **Extending**, on the other hand, adds new functionality by adding behavior beyond built-in
  methods. This could include processing data outside the package, or generating custom content (like
  HTML or images) that gets integrated into your table.

All approaches are valuable contributions to the **Great Tables** ecosystem, and the choice between
them depends on whether you're making it easier to access existing tooling or creating entirely new
capabilities.

The examples on this page use a few columns of the [gtcars](../reference/data.gtcars.md#great_tables.data.gtcars) dataset.

```{.python .cell-code}
import polars as pl
from great_tables import GT, data, loc, style

cars = (
    data.pl.gtcars.select("model", "year", "hp", "trq", "mpg_h")
    .head(5)
    .with_columns(pl.col("hp", "trq", "mpg_h").cast(pl.Int64))
)

gt_cars = GT(cars, rowname_col="model")

gt_cars
```

*\[Rich HTML output --- view on the documentation site\]*

## Wrapping

Let's wrap [tab\_style()](../reference/GT.tab_style.md#great_tables.GT.tab_style) to perform a specific action supported by the general function.
[tab\_style()](../reference/GT.tab_style.md#great_tables.GT.tab_style) takes `locations=` and `style=` parameters, so let's assign those. Something this
lightweight might be useful for someone who knows what effect they want, but doesn't want to
investigate the entire space of options for styling.

```{.python .cell-code}
def highlight_cols(gt: GT, columns: str | list[str]) -> GT:
    locations = [
        loc.body(columns=columns),
        loc.column_labels(columns=columns),
    ]

    # Make the wrapped tab_style call
    return gt.tab_style(
        style=style.fill(color="lightblue"),
        locations=locations,
    )
```

The function takes the table first, so it can be called as `highlight_cols(gt_cars, columns="hp")`.
In a chain of methods, [pipe()](../reference/GT.pipe.md#great_tables.GT.pipe) calls it for you: it passes the table to the function, along
with any other arguments you give, and returns what the function returns. The chain then reads in
the order the steps happen.

```{.python .cell-code}
gt_cars.tab_header(title="Five Supercars").pipe(highlight_cols, columns="hp")
```

*\[Rich HTML output --- view on the documentation site\]*

In fact, many of the functions in [**gt-extras**](https://posit-dev.github.io/gt-extras/) are
wrappers. What you see above is pulled from the source code for the function
[`gt_highlight_cols()`](https://posit-dev.github.io/gt-extras/reference/gt_highlight_cols), which is
a wrapper function that doesn't add *new* functionality to **Great Tables**, but instead makes a
common action much easier.

## Composing

A little more complex than wrapping, we can also compose methods to perform several steps, such as
applying multiple styles, formatting, or themes all at once.

Here's a flavor of the composed methods that **gt-extras** used in the
[ESPN theme](https://posit-dev.github.io/gt-extras/reference/gt_theme_espn):

```{.python .cell-code}
from great_tables import google_font


def some_theme(gt: GT) -> GT:
    return (
        gt.opt_all_caps()
        .opt_table_font(
            font=google_font("Lato"),
            weight=400,
        )
        .opt_row_striping()
    )


gt_cars.pipe(some_theme)
```

*\[Rich HTML output --- view on the documentation site\]*

This is where composing really shines. Maybe you want a very standardized look, or you want all of
your tables to mimic your favorite one. Take advantage of [tab\_options()](../reference/GT.tab_options.md#great_tables.GT.tab_options) for your own versions
of the [premade themes](themes.md), with styles from any of the
[table options](table-options.md) of your choosing.

## Extending

Perhaps the most complex, this involves new behavior not supported by **Great Tables** methods
alone. Formatting values is a common way to do this. The function below shows every value under a
threshold as less than the threshold, rather than as itself.

```{.python .cell-code}
def fmt_threshold(gt: GT, columns: str | list[str], threshold: float) -> GT:
    """Format values under the threshold as '<threshold'."""

    def _truncate(val: float | None) -> str:
        if val is None:
            return ""
        return f"&lt;{threshold}" if val < threshold else str(val)

    return gt.fmt(_truncate, columns=columns)


gt_cars.pipe(fmt_threshold, columns="mpg_h", threshold=20)
```

*\[Rich HTML output --- view on the documentation site\]*

A formatter's output is treated as HTML, so the `<` is written as `&lt;` (see
[HTML Escaping of Cell Values](formatting-values.md#html-escaping-of-cell-values)).

Alternatively, we can extend the post-processing step by building an HTML string containing two
side-by-side tables. This function takes two separate [GT](../reference/GT.md#great_tables.GT) objects, renders them as HTML using
[as\_raw\_html()](../reference/GT.as_raw_html.md#great_tables.GT.as_raw_html), and then joins them in a custom HTML structure, which would not be possible
with **Great Tables** methods alone.

```{.python .cell-code}
from IPython.display import HTML


def double_table(gt1: GT, gt2: GT) -> str:
    table_1_html = gt1.as_raw_html()
    table_2_html = gt2.as_raw_html()

    return (
        '<div style="display: flex; gap: 20px;">'
        f"<div>{table_1_html}</div><div>{table_2_html}</div>"
        "</div>"
    )


HTML(
    double_table(
        GT(cars.select("model", "hp", "trq")).tab_header(title="Power"),
        GT(cars.select("model", "mpg_h")).tab_header(title="Economy"),
    )
)
```

*\[Rich HTML output --- view on the documentation site\]*

The function returns a string of HTML rather than a [GT](../reference/GT.md#great_tables.GT) object, so it ends a chain rather than
continuing it. `HTML()` (from IPython) shows the string in a notebook or a Quarto document.

Again, this is a sneak peek of the **gt-extras** function,
[`gt_two_column_layout()`](https://posit-dev.github.io/gt-extras/reference/gt_two_column_layout),
which does a little more heavy lifting than **Great Tables** itself supports. This time, we're
adding new behavior.

# Extending with Plots

Embedded plots in tables (also known as sparklines) are a powerful tool. So much so that some
plotting is already built in, called [nanoplots](nanoplots.md). But there are endless plot
types you could want in your great tables, and for these [fmt()](../reference/GT.fmt.md#great_tables.GT.fmt) is your friend.

When deciding between nanoplots and custom plot extensions, consider what you need. Nanoplots handle
the most common cases (line, bar, and box plots) with built-in interactivity and consistent styling
that matches your table's look. Reach for custom plot extensions when you need a chart type that
nanoplots don't support (scatter plots, pie charts, gauges, heatmap cells) or when you want full
control over the rendering using a specific plotting library's aesthetics and capabilities.

The key to adding custom plots to your tables is using [fmt()](../reference/GT.fmt.md#great_tables.GT.fmt) with a function that converts
your data values into visual representations. Your formatting function should take a value from your
table and return an HTML string containing your plot (whether that's an SVG, a series of styled
`<div>` elements, or even embedded images).

Here's a basic pattern for a plot extension. The function draws an SVG bar for each value (100
pixels long for 800 hp) and keeps the number beside it. Any plotting library, or plain HTML and CSS,
could make the plot instead.

```{.python .cell-code}
def hp_bar(value: int) -> str:
    width = round(value / 8)
    bar = (
        f'<svg width="100" height="12" aria-hidden="true">'
        f'<rect width="{width}" height="12" fill="steelblue"></rect></svg>'
    )
    return f"{bar} {value}"


gt_cars.fmt(fns=hp_bar, columns="hp")
```

*\[Rich HTML output --- view on the documentation site\]*

The bar is hidden from screen readers (`aria-hidden="true"`), since the number beside it says the
same thing (see [Accessibility](accessibility.md)).

Check out this [blog post](https://opensource.posit.co/blog/2025-07-03_plots-in-tables/) for a deeper dive into different
approaches for creating plots in tables.

# Extending with Icons

They say a picture is worth a thousand words. Maybe you want to take [fmt\_icon()](../reference/GT.fmt_icon.md#great_tables.GT.fmt_icon) and run with
it, but with your own custom icon sets or specialized styling needs. For example:

* *Create domain-specific icon mappings:* automatically map data values to meaningful icons (like
  status indicators, ratings, or categories).
* *Apply custom styling:* add animations, colors, or hover effects to your icons.

Here's an example of how you might create a custom icon extension that maps numerical ratings to
star icons:

```{.python .cell-code}
def fmt_star_rating(filled_stars: int) -> str:
    star_html = "★" * filled_stars
    return (
        f'<span style="color: gold; font-size: 18px;" role="img" '
        f'aria-label="{filled_stars} out of 5 stars">{star_html}</span>'
    )


reviews = pl.DataFrame({
    "dish": ["Margherita", "Quattro Formaggi", "Hawaiian"],
    "stars": [5, 4, 2],
})

# Again, `fmt()` comes in handy!
GT(reviews, rowname_col="dish").fmt(fns=fmt_star_rating, columns="stars")
```

*\[Rich HTML output --- view on the documentation site\]*

# Gathering Add-ons in a Namespace

Once you have a few add-on functions (for a package, or for all of your team's tables), they can be
gathered in a class and registered as a *namespace* with [register\_gt\_namespace()](../reference/register_gt_namespace.md#great_tables.register_gt_namespace). The class takes
a table when it's created, and its methods return tables. Here the namespace is called `my`, and its
methods call the `highlight_cols()` and `fmt_threshold()` functions from above.

```{.python .cell-code}
from great_tables import register_gt_namespace


@register_gt_namespace("my")
class MyAddOns:
    def __init__(self, gt: GT):
        self._gt = gt

    def highlight_cols(self, columns: str | list[str]) -> GT:
        return highlight_cols(self._gt, columns=columns)

    def fmt_threshold(self, columns: str | list[str], threshold: float) -> GT:
        return fmt_threshold(self._gt, columns=columns, threshold=threshold)
```

Every table now has these methods under `my`, so they're called like the built-in methods, and the
chain goes on after them.

```{.python .cell-code}
gt_cars.my.fmt_threshold(columns="mpg_h", threshold=20).my.highlight_cols(columns="hp")
```

*\[Rich HTML output --- view on the documentation site\]*

Since the methods are under the namespace's name, they can't stand in for the built-in methods, or
for those of another package's namespace, and the name itself can't be one that [GT](../reference/GT.md#great_tables.GT) already uses. A
package registers its namespace when it's imported. The namespace is added at run time, so notebooks
can complete its name, but type checkers don't know of it. For code that's type checked, the class
can be used on its own, as `MyAddOns(gt_cars).highlight_cols(columns="hp")`.

# Beyond

For inspiration on ways to extend **Great Tables**, check out
[**gt-extras**](https://posit-dev.github.io/gt-extras/) and its
[source code](https://github.com/posit-dev/gt-extras).

| Function                                                                                             | Type    |
| ---------------------------------------------------------------------------------------------------- | ------- |
| [gt\_plt\_bar](https://posit-dev.github.io/gt-extras/reference/gt_plt_bar)                           | Extend  |
| [gt\_color\_box](https://posit-dev.github.io/gt-extras/reference/gt_color_box)                       | Extend  |
| [gt\_data\_color\_by\_group](https://posit-dev.github.io/gt-extras/reference/gt_data_color_by_group) | Wrap    |
| [gt\_add\_divider](https://posit-dev.github.io/gt-extras/reference/gt_add_divider)                   | Wrap    |
| [gt\_theme\_538](https://posit-dev.github.io/gt-extras/reference/gt_theme_538)                       | Compose |

Its functions take the table first, like the ones on this page, so they work with [pipe()](../reference/GT.pipe.md#great_tables.GT.pipe) too.
Here a theme from **gt-extras** and one of its plots are added to the table in a single chain
(installed with `pip install gt-extras`).

```{.python .cell-code}
import gt_extras as gte

gt_cars.pipe(gte.gt_theme_538).pipe(gte.gt_plt_bar, columns="hp", keep_columns=True)
```

*\[Rich HTML output --- view on the documentation site\]*

Extensions like these keep a table's code short and its look consistent, and the add-on functions
you write for your own tables can grow into a package of their own. Next,
[Accessibility](accessibility.md) covers how to make tables that every reader can use.
