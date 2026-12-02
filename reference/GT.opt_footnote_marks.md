# GT.opt_footnote_marks()

Option to modify the set of footnote marks.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_options.py#L782-L855)

``` python
GT.opt_footnote_marks(marks="numbers")
```

Alter the footnote marks for any footnotes that may be present in the table. Either a list of marks can be provided (including Unicode characters), or, a specific keyword could be used to signify a preset sequence. This method serves as a shortcut for using `tab_options(footnotes_marks=<marks>)`.

We can supply a list of strings that will represent the series of marks. The series of footnote marks is recycled when its usage goes beyond the length of the set. At each cycle, the marks are simply doubled, tripled, and so on (e.g., `*` -\> `**` -\> `***`). The option exists for providing keywords for certain types of footnote marks. The keywords are

- `"numbers"`: numeric marks, they begin from 1 and these marks are not subject to recycling behavior
- `"letters"`: lowercase alphabetic marks, the 26 lowercase letters of the Roman alphabet
- `"LETTERS"`: uppercase alphabetic marks, the 26 uppercase letters of the Roman alphabet
- `"standard"`: symbolic marks, four symbols in total
- `"extended"`: symbolic marks, extends the standard set by adding two more symbols, making six

## Parameters

`marks: str | list[str] = "numbers"`  
Either a list of strings that will represent the series of marks or a keyword string that represents a preset sequence of marks. The valid keywords are: `"numbers"` (for numeric marks), `"letters"` and `"LETTERS"` (for lowercase and uppercase alphabetic marks), `"standard"` (for a traditional set of four symbol marks), and `"extended"` (which adds two more symbols to the standard set).

## Returns

`GT`  
The GT object is returned. This is the same object that the method is called on so that we can facilitate method chaining.

## Examples

Let's make a table with three footnotes, which are marked with numbers by default.

``` python
from great_tables import GT, exibble, loc

gt_tbl = (
    GT(exibble[["num", "char", "currency"]].head(4))
    .tab_footnote("A number.", locations=loc.body(columns="num", rows=[0]))
    .tab_footnote("A fruit.", locations=loc.body(columns="char", rows=[1]))
    .tab_footnote("Money.", locations=loc.column_labels(columns="currency"))
)

gt_tbl
```

| num         | char    | currency1 |
|-------------|---------|-----------|
| 2 0.1111    | apricot | 49.95     |
| 2.222       | banana3 | 17.95     |
| 33.33       | coconut | 1.39      |
| 444.4       | durian  | 65100.0   |
| 1 Money.    |         |           |
| 2 A number. |         |           |
| 3 A fruit.  |         |           |

With the `"standard"` keyword, the marks are symbols instead.

``` python
gt_tbl.opt_footnote_marks(marks="standard")
```

| num         | char    | currency\* |
|-------------|---------|------------|
| † 0.1111    | apricot | 49.95      |
| 2.222       | banana‡ | 17.95      |
| 33.33       | coconut | 1.39       |
| 444.4       | durian  | 65100.0    |
| \* Money.   |         |            |
| † A number. |         |            |
| ‡ A fruit.  |         |            |

A list of strings gives marks of our own (here, Greek letters), used in order.

``` python
gt_tbl.opt_footnote_marks(marks=["α", "β", "γ"])
```

| num         | char    | currencyα |
|-------------|---------|-----------|
| β 0.1111    | apricot | 49.95     |
| 2.222       | bananaγ | 17.95     |
| 33.33       | coconut | 1.39      |
| 444.4       | durian  | 65100.0   |
| α Money.    |         |           |
| β A number. |         |           |
| γ A fruit.  |         |           |
