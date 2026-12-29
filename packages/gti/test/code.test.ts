import { describe, expect, it } from "vitest";
import { pyDate, pyNumber, viewCode } from "../src/code";
import type { FilterQuery } from "../src/filter";
import type { SortKey } from "../src/sort";
import type { CodeBackend, CodeColumnSpec, CodeSpec, FilterSpec } from "../src/spec";

// (As tests/test_gti_query.py has them, for `query_code()`: a pandas frame of `name`, `num`, a
// float column with a missing value, `few`, and `flag`)
const FILTERS: FilterSpec[] = [
  { column: "name", type: "text", values: null },
  { column: "num", type: "range", values: [1.5, 2.0, 3.0] },
  { column: "few", type: "facet", values: ["x", "y"] },
  { column: "flag", type: "facet", values: [false, true] },
];

const column = (dtype: CodeColumnSpec["dtype"], literals: (string | null)[] | null = null, nullable = false) => ({
  dtype,
  nullable,
  literals,
});

const SPEC: CodeSpec = {
  backend: "pandas",
  columns: {
    name: column("string"),
    num: column("float"),
    few: column("string", ['"x"', '"y"']),
    flag: column("other", ["False", "True"]),
  },
};

const code = (
  query: FilterQuery | null,
  sort: SortKey[],
  backend: CodeBackend,
  {
    filters = FILTERS,
    spec = SPEC,
    hidden = [],
    groupBy = null,
  }: { filters?: FilterSpec[]; spec?: CodeSpec; hidden?: string[]; groupBy?: string | null } = {},
) => viewCode(query, sort, hidden, filters, spec, backend, groupBy);

describe("pyNumber", () => {
  it("writes whole numbers as integers", () => {
    expect(pyNumber(10000)).toBe("10000");
    expect(pyNumber(-3)).toBe("-3");
    expect(pyNumber(-0)).toBe("0");
    // (Every digit, as Python's `int()` of the double has them)
    expect(pyNumber(2 ** 60)).toBe("1152921504606846976");
    expect(pyNumber(1e30)).toBe("1000000000000000019884624838656");
  });

  it("writes other numbers as Python's `repr()` of a float does", () => {
    expect(pyNumber(1.5)).toBe("1.5");
    expect(pyNumber(-0.25)).toBe("-0.25");
    expect(pyNumber(0.1 + 0.2)).toBe("0.30000000000000004");
    expect(pyNumber(0.0001)).toBe("0.0001");
    expect(pyNumber(0.00012)).toBe("0.00012");
    expect(pyNumber(1e-5)).toBe("1e-05");
    expect(pyNumber(-1.5e-7)).toBe("-1.5e-07");
    expect(pyNumber(5e-324)).toBe("5e-324");
    expect(pyNumber(123456.789)).toBe("123456.789");
  });
});

describe("pyDate", () => {
  it("writes a date as Python's `repr()` of a date does", () => {
    expect(pyDate("2015-06-05", false)).toBe("datetime.date(2015, 6, 5)");
    expect(pyDate("0001-01-01", false)).toBe("datetime.date(1, 1, 1)");
  });

  it("writes a date and time as Python's `repr()` of a datetime does, a date as its midnight", () => {
    expect(pyDate("2015-06-05", true)).toBe("datetime.datetime(2015, 6, 5, 0, 0)");
    expect(pyDate("2015-06-05T09:30", true)).toBe("datetime.datetime(2015, 6, 5, 9, 30)");
    expect(pyDate("2015-06-05T09:30:00", true)).toBe("datetime.datetime(2015, 6, 5, 9, 30)");
    expect(pyDate("2015-06-05T09:30:07", true)).toBe("datetime.datetime(2015, 6, 5, 9, 30, 7)");
    expect(pyDate("2015-06-05T09:30:00.5", true)).toBe("datetime.datetime(2015, 6, 5, 9, 30, 0, 500000)");
    expect(pyDate("2015-06-05T09:30:01.000001", true)).toBe("datetime.datetime(2015, 6, 5, 9, 30, 1, 1)");
  });
});

describe("viewCode", () => {
  const query: FilterQuery = {
    and: [
      { col: "num", op: "gte", value: 1.5 },
      { col: "few", op: "in", value: ["x", null] },
    ],
  };
  const sort = [
    { column: "num", descending: true },
    { column: "name", descending: false },
  ];

  it("writes Polars code", () => {
    expect(code(query, sort, "polars")).toBe(
      "import polars as pl\n\n" +
        "df.filter(\n" +
        '    (pl.col("num") >= 1.5) & pl.col("num").is_finite(),\n' +
        '    pl.col("few").is_in(["x"]) | pl.col("few").is_null(),\n' +
        ').sort(["num", "name"], descending=[True, False], nulls_last=True, maintain_order=True)\n',
    );
  });

  it("writes pandas code", () => {
    expect(code(query, sort, "pandas")).toBe(
      "import numpy as np\n\n" +
        "df[\n" +
        '    ((df["num"] >= 1.5) & np.isfinite(df["num"]))\n' +
        '    & (df["few"].isin(["x"]) | df["few"].isna())\n' +
        '].sort_values(["num", "name"], ascending=[False, True], na_position="last", kind="stable")\n',
    );
    // (A term on its own isn't in parentheses)
    expect(code({ and: [{ col: "flag", op: "in", value: [true] }] }, [], "pandas")).toBe(
      'df[\n    df["flag"].isin([True])\n]\n',
    );
    // (A bool filter's as a facet's)
    const filters = FILTERS.map((filter) => (filter.column === "flag" ? { ...filter, type: "bool" as const } : filter));
    expect(code({ and: [{ col: "flag", op: "in", value: [false] }] }, [], "pandas", { filters })).toBe(
      'df[\n    df["flag"].isin([False])\n]\n',
    );
    expect(code({ and: [{ col: "flag", op: "in", value: [null] }] }, [], "pandas", { filters })).toBe(
      'df[\n    df["flag"].isna()\n]\n',
    );
  });

  it("writes Narwhals code", () => {
    expect(code(query, sort, "narwhals")).toBe(
      "import narwhals as nw\n\n" +
        "(\n" +
        "    nw.from_native(df)\n" +
        "    .filter(\n" +
        '        (nw.col("num") >= 1.5) & nw.col("num").is_finite(),\n' +
        '        nw.col("few").is_in(["x"]) | nw.col("few").is_null(),\n' +
        "    )\n" +
        '    .with_row_index("_row")\n' +
        '    .with_columns((nw.col("num").is_nan() & ~nw.col("num").is_null()).fill_null(False).alias("_nan_num"))\n' +
        '    .sort(["_nan_num", "num", "name", "_row"], descending=[True, True, False, False], nulls_last=True)\n' +
        '    .drop(["_row", "_nan_num"])\n' +
        "    .to_native()\n" +
        ")\n",
    );
  });

  it("writes the whole table without a view", () => {
    expect(code(null, [], "polars")).toBe("import polars as pl\n\ndf\n");
    expect(code(null, [], "pandas")).toBe("df\n");
    expect(code({ and: [] }, [], "narwhals")).toBe("import narwhals as nw\n\n(\n    nw.from_native(df)\n    .to_native()\n)\n");
  });

  it("drops the columns hidden, after the filter and sort", () => {
    const hidden = ["few", 'a"b'];
    const one: FilterQuery = { and: [{ col: "num", op: "lte", value: 2 }] };
    const by = [{ column: "name", descending: false }];
    expect(code(one, by, "polars", { hidden })).toBe(
      "import polars as pl\n\n" +
        "df.filter(\n" +
        '    (pl.col("num") <= 2) & pl.col("num").is_finite(),\n' +
        ').sort(["name"], descending=[False], nulls_last=True, maintain_order=True).drop(["few", "a\\"b"])\n',
    );
    expect(code(null, [], "pandas", { hidden })).toBe('df.drop(columns=["few", "a\\"b"])\n');
    expect(code(null, by, "narwhals", { hidden })).toBe(
      "import narwhals as nw\n\n" +
        "(\n" +
        "    nw.from_native(df)\n" +
        '    .with_row_index("_row")\n' +
        '    .sort(["name", "_row"], descending=[False, False], nulls_last=True)\n' +
        '    .drop(["_row"])\n' +
        '    .drop(["few", "a\\"b"])\n' +
        "    .to_native()\n" +
        ")\n",
    );
  });

  it("matches text as the column's values, lowercased, and missing values", () => {
    const text: FilterQuery = {
      and: [
        { col: "name", op: "contains", value: "É" },
        { col: "few", op: "in", value: [null] },
      ],
    };
    expect(code(text, [], "polars")).toBe(
      "import polars as pl\n\n" +
        "df.filter(\n" +
        '    pl.col("name").str.to_lowercase().str.contains("é", literal=True),\n' +
        '    pl.col("few").is_null(),\n' +
        ")\n",
    );
    // (As text, for a column that isn't of strings)
    const other = { ...SPEC, columns: { ...SPEC.columns, name: column("other") } };
    const name: FilterQuery = { and: [{ col: "name", op: "contains", value: 'a"b' }] };
    expect(code(name, [], "pandas", { spec: other })).toBe(
      'df[\n    df["name"].astype(str).str.contains("a\\"b", case=False, regex=False, na=False)\n]\n',
    );
    expect(code(name, [], "narwhals", { spec: other })).toContain(
      'nw.col("name").cast(nw.String).str.to_lowercase().str.contains("a\\"b", literal=True),',
    );
    // (Blank text keeps every row)
    expect(code({ and: [{ col: "name", op: "contains", value: " " }] }, [], "pandas")).toBe("df\n");
  });

  it("writes a facet's values as Python, from the spec", () => {
    const filters: FilterSpec[] = [
      { column: "d", type: "facet", values: ["2020-01-02", "2021-03-04"] },
      { column: "c", type: "facet", values: ["lo", "hi"] },
      { column: "z", type: "facet", values: [-1.5, 0, 2] },
    ];
    const spec: CodeSpec = {
      backend: "polars",
      columns: {
        d: column("other", ["datetime.date(2020, 1, 2)", "datetime.date(2021, 3, 4)"]),
        c: column("categorical", ['"lo"', '"hi"']),
        z: column("float", ["-1.5", "0.0", "2.0"]),
      },
    };
    const query: FilterQuery = {
      and: [
        { col: "d", op: "in", value: ["2021-03-04"] },
        { col: "c", op: "in", value: ["hi", "lo"] },
        { col: "z", op: "in", value: [0, 2] },
      ],
    };
    expect(code(query, [], "polars", { filters, spec })).toBe(
      "import datetime\nimport polars as pl\n\n" +
        "df.filter(\n" +
        '    pl.col("d").is_in([datetime.date(2021, 3, 4)]),\n' +
        '    pl.col("c").cast(pl.String).is_in(["hi", "lo"]),\n' +
        '    pl.col("z").is_in([0.0, 2.0]),\n' +
        ")\n",
    );
    // (Narwhals has both zeros of floats, which PyArrow tells apart; pandas doesn't cast categories)
    expect(code(query, [], "narwhals", { filters, spec })).toContain('nw.col("z").is_in([2.0, -0.0, 0.0]),');
    expect(code(query, [], "pandas", { filters, spec })).toContain('(df["c"].isin(["hi", "lo"]))');
  });

  it("can't write a value the spec has no Python for", () => {
    const filters: FilterSpec[] = [{ column: "t", type: "facet", values: ["1 day, 0:00:00"] }];
    const spec: CodeSpec = { backend: "polars", columns: { t: column("other", [null]) } };
    const query: FilterQuery = { and: [{ col: "t", op: "in", value: ["1 day, 0:00:00"] }] };
    expect(() => code(query, [], "polars", { filters, spec })).toThrow(RangeError);
    // (But a missing value, it can)
    expect(code({ and: [{ col: "t", op: "in", value: [null] }] }, [], "polars", { filters, spec })).toContain(
      'pl.col("t").is_null(),',
    );
  });

  it("keeps pandas' nullable comparisons from being missing", () => {
    const spec = { ...SPEC, columns: { ...SPEC.columns, num: column("other", null, true) } };
    const query: FilterQuery = {
      and: [
        { col: "num", op: "gte", value: 1 },
        { col: "num", op: "lte", value: 2.5 },
      ],
    };
    expect(code(query, [], "pandas", { spec })).toBe(
      'df[\n    ((df["num"] >= 1).fillna(False))\n    & ((df["num"] <= 2.5).fillna(False))\n]\n',
    );
    // (Which Polars and Narwhals don't need)
    expect(code(query, [], "polars", { spec })).toContain('    pl.col("num") >= 1,\n    pl.col("num") <= 2.5,\n');
  });

  it("writes a date filter's bounds as dates, or datetimes for a column with times", () => {
    const filters: FilterSpec[] = [
      { column: "d", type: "date", values: ["2015-06-15"] },
      { column: "t", type: "date", values: ["2015-06-15T09:30:00"] },
    ];
    const spec: CodeSpec = { backend: "polars", columns: { d: column("date"), t: column("datetime", null, true) } };
    const query: FilterQuery = {
      and: [
        { col: "d", op: "gte", value: "2015-06-15" },
        { col: "t", op: "lte", value: "2015-06-15" },
      ],
    };
    expect(code(query, [], "polars", { filters, spec })).toBe(
      "import datetime\nimport polars as pl\n\ndf.filter(\n" +
        '    pl.col("d") >= datetime.date(2015, 6, 15),\n' +
        '    pl.col("t") <= datetime.datetime(2015, 6, 15, 0, 0),\n)\n',
    );
    expect(code(query, [], "pandas", { filters, spec })).toBe(
      "import datetime\n\ndf[\n" +
        '    (df["d"] >= datetime.date(2015, 6, 15))\n' +
        '    & ((df["t"] <= datetime.datetime(2015, 6, 15, 0, 0)).fillna(False))\n]\n',
    );
    expect(code(query, [], "narwhals", { filters, spec })).toContain(
      '        nw.col("d") >= datetime.date(2015, 6, 15),\n        nw.col("t") <= datetime.datetime(2015, 6, 15, 0, 0),\n',
    );
  });

  describe("of groups", () => {
    const query: FilterQuery = {
      and: [
        { col: "few", op: "in", value: ["x"] },
        { or: [{ col: "num", op: "gte", value: 2 }, { col: "name", op: "contains", value: "Ab" }] },
        { not: { col: "flag", op: "in", value: [true, null] } },
        { not: { not: { col: "num", op: "lte", value: 3 } } },
        {
          or: [
            { and: [{ col: "few", op: "in", value: ["y"] }, { col: "num", op: "lte", value: 1.5 }] },
            { not: { or: [{ col: "name", op: "contains", value: "q" }, { col: "flag", op: "in", value: [null] }] } },
          ],
        },
      ],
    };
    const terms = (ns: string) => [
      `${ns}.col("few").is_in(["x"])`,
      `((${ns}.col("num") >= 2) & ${ns}.col("num").is_finite()) | ${ns}.col("name").str.to_lowercase().str.contains("ab", literal=True)`,
      `~(${ns}.col("flag").is_in([True]) | ${ns}.col("flag").is_null()).fill_null(False)`,
      `~(~((${ns}.col("num") <= 3) & ${ns}.col("num").is_finite()).fill_null(False)).fill_null(False)`,
      `(${ns}.col("few").is_in(["y"]) & (${ns}.col("num") <= 1.5) & ${ns}.col("num").is_finite()) | ` +
        `~(${ns}.col("name").str.to_lowercase().str.contains("q", literal=True) | ${ns}.col("flag").is_null()).fill_null(False)`,
    ];

    it("writes them with `|`, `&` and `~`, a `not` keeping missing values, for Polars and Narwhals", () => {
      expect(code(query, [], "polars")).toBe(
        `import polars as pl\n\ndf.filter(\n${terms("pl").map((term) => `    ${term},\n`).join("")})\n`,
      );
      expect(code(query, [], "narwhals")).toBe(
        "import narwhals as nw\n\n(\n    nw.from_native(df)\n    .filter(\n" +
          terms("nw").map((term) => `        ${term},\n`).join("") +
          "    )\n    .to_native()\n)\n",
      );
    });

    it("writes them for pandas, whose terms are never missing", () => {
      expect(code(query, [], "pandas")).toBe(
        "import numpy as np\n\ndf[\n" +
          '    (df["few"].isin(["x"]))\n' +
          '    & (((df["num"] >= 2) & np.isfinite(df["num"])) | df["name"].str.contains("ab", case=False, regex=False, na=False))\n' +
          '    & (~(df["flag"].isin([True]) | df["flag"].isna()))\n' +
          '    & (~~((df["num"] <= 3) & np.isfinite(df["num"])))\n' +
          '    & ((df["few"].isin(["y"]) & (df["num"] <= 1.5) & np.isfinite(df["num"])) | ' +
          '~(df["name"].str.contains("q", case=False, regex=False, na=False) | df["flag"].isna()))\n' +
          "]\n",
      );
      // (A nullable comparison, filled, is an atom)
      const spec = { ...SPEC, columns: { ...SPEC.columns, num: column("other", null, true) } };
      expect(code({ and: [{ not: { col: "num", op: "gte", value: 2 } }] }, [], "pandas", { spec })).toBe(
        'df[\n    ~(df["num"] >= 2).fillna(False)\n]\n',
      );
    });
  });

  describe("of is_null clauses", () => {
    const query: FilterQuery = {
      and: [
        { col: "num", op: "is_null" },
        { not: { col: "name", op: "is_null" } },
        { or: [{ col: "few", op: "is_null" }, { not: { col: "num", op: "is_null" } }] },
      ],
    };

    it("writes `is_null()`, and `is_nan()` for a float's, for Polars and Narwhals", () => {
      const terms = (ns: string) => [
        `${ns}.col("num").is_null() | ${ns}.col("num").is_nan()`,
        `~${ns}.col("name").is_null().fill_null(False)`,
        `${ns}.col("few").is_null() | ~(${ns}.col("num").is_null() | ${ns}.col("num").is_nan()).fill_null(False)`,
      ];
      expect(code(query, [], "polars")).toBe(
        `import polars as pl\n\ndf.filter(\n${terms("pl").map((term) => `    ${term},\n`).join("")})\n`,
      );
      expect(code(query, [], "narwhals")).toBe(
        "import narwhals as nw\n\n(\n    nw.from_native(df)\n    .filter(\n" +
          terms("nw").map((term) => `        ${term},\n`).join("") +
          "    )\n    .to_native()\n)\n",
      );
    });

    it("writes `isna()`, which has a float's NaN already, for pandas", () => {
      expect(code(query, [], "pandas")).toBe(
        "df[\n" +
          '    (df["num"].isna())\n' +
          '    & (~df["name"].isna())\n' +
          '    & (df["few"].isna() | ~df["num"].isna())\n' +
          "]\n",
      );
    });
  });

  describe("of matches clauses", () => {
    const query: FilterQuery = {
      and: [
        { col: "name", op: "matches", value: '(?i)^a.\\d/"' },
        { not: { col: "few", op: "matches", value: "[x&]" } },
        { or: [{ col: "flag", op: "matches", value: "^T" }, { col: "num", op: "is_null" }] },
      ],
    };

    it("writes `str.contains()` of the pattern as the code reads it, for Polars and Narwhals", () => {
      const terms = (ns: string) => [
        `${ns}.col("name").str.contains("(?i)^a.[0-9]/\\"")`,
        `~${ns}.col("few").str.contains("[x\\\\&]").fill_null(False)`,
        `${ns}.col("flag").cast(${ns}.String).str.contains("^T") | ${ns}.col("num").is_null() | ${ns}.col("num").is_nan()`,
      ];
      expect(code(query, [], "polars")).toBe(
        `import polars as pl\n\ndf.filter(\n${terms("pl").map((term) => `    ${term},\n`).join("")})\n`,
      );
      expect(code(query, [], "narwhals")).toBe(
        "import narwhals as nw\n\n(\n    nw.from_native(df)\n    .filter(\n" +
          terms("nw").map((term) => `        ${term},\n`).join("") +
          "    )\n    .to_native()\n)\n",
      );
    });

    it("writes `str.contains()` with `regex=True`, a missing value not matching, for pandas", () => {
      expect(code(query, [], "pandas")).toBe(
        "df[\n" +
          '    (df["name"].str.contains("(?i)^a.[0-9]/\\"", regex=True, na=False))\n' +
          '    & (~df["few"].str.contains("[x\\\\&]", regex=True, na=False))\n' +
          '    & (df["flag"].astype(str).str.contains("^T", regex=True, na=False) | df["num"].isna())\n' +
          "]\n",
      );
    });
  });

  describe("of gt and lt clauses", () => {
    const filters: FilterSpec[] = [...FILTERS, { column: "t", type: "date", values: ["2015-06-05T09:30:00"] }];
    const spec: CodeSpec = { ...SPEC, columns: { ...SPEC.columns, t: column("datetime") } };
    const query: FilterQuery = {
      and: [
        { col: "num", op: "gte", value: 2 },
        { col: "num", op: "lt", value: 4 },
        { col: "t", op: "lt", value: "2015-06-05T09:30" },
        { or: [{ col: "t", op: "gt", value: "2015-06-05" }, { not: { col: "num", op: "gt", value: 1.5 } }] },
      ],
    };

    it("writes `>` and `<`, a float's finite, for Polars and Narwhals", () => {
      const terms = (ns: string) => [
        `(${ns}.col("num") >= 2) & ${ns}.col("num").is_finite()`,
        `(${ns}.col("num") < 4) & ${ns}.col("num").is_finite()`,
        `${ns}.col("t") < datetime.datetime(2015, 6, 5, 9, 30)`,
        `(${ns}.col("t") > datetime.datetime(2015, 6, 5, 0, 0)) | ` +
          `~((${ns}.col("num") > 1.5) & ${ns}.col("num").is_finite()).fill_null(False)`,
      ];
      expect(code(query, [], "polars", { filters, spec })).toBe(
        `import datetime\nimport polars as pl\n\ndf.filter(\n${terms("pl").map((term) => `    ${term},\n`).join("")})\n`,
      );
      expect(code(query, [], "narwhals", { filters, spec })).toBe(
        "import datetime\nimport narwhals as nw\n\n(\n    nw.from_native(df)\n    .filter(\n" +
          terms("nw").map((term) => `        ${term},\n`).join("") +
          "    )\n    .to_native()\n)\n",
      );
    });

    it("writes `>` and `<`, a float's finite, for pandas", () => {
      expect(code(query, [], "pandas", { filters, spec })).toBe(
        "import datetime\nimport numpy as np\n\ndf[\n" +
          '    ((df["num"] >= 2) & np.isfinite(df["num"]))\n' +
          '    & ((df["num"] < 4) & np.isfinite(df["num"]))\n' +
          '    & (df["t"] < datetime.datetime(2015, 6, 5, 9, 30))\n' +
          '    & ((df["t"] > datetime.datetime(2015, 6, 5, 0, 0)) | ~((df["num"] > 1.5) & np.isfinite(df["num"])))\n' +
          "]\n",
      );
    });
  });

  describe("of top_n and bottom_n clauses", () => {
    const filters: FilterSpec[] = [
      ...FILTERS,
      { column: "t", type: "date", values: ["2015-06-05T09:30:00"] },
      { column: "i", type: "range", values: [1, 2] },
    ];
    const spec: CodeSpec = { ...SPEC, columns: { ...SPEC.columns, t: column("datetime"), i: column("integer", null, true) } };
    const query: FilterQuery = {
      and: [
        { col: "num", op: "top_n", value: 3 },
        { col: "t", op: "bottom_n", value: 1 },
        { or: [{ col: "i", op: "top_n", value: 2 }, { not: { col: "num", op: "bottom_n", value: 10 } }] },
      ],
    };

    it("writes a rank, a float's NaN and infinities not ranked, for Polars and Narwhals", () => {
      const terms = (ns: string) => [
        `${ns}.when(${ns}.col("num").is_finite()).then(${ns}.col("num")).rank("min", descending=True) <= 3`,
        `${ns}.col("t").rank("min") <= 1`,
        `(${ns}.col("i").rank("min", descending=True) <= 2) | ` +
          `~(${ns}.when(${ns}.col("num").is_finite()).then(${ns}.col("num")).rank("min") <= 10).fill_null(False)`,
      ];
      expect(code(query, [], "polars", { filters, spec })).toBe(
        `import polars as pl\n\ndf.filter(\n${terms("pl").map((term) => `    ${term},\n`).join("")})\n`,
      );
      expect(code(query, [], "narwhals", { filters, spec })).toBe(
        "import narwhals as nw\n\n(\n    nw.from_native(df)\n    .filter(\n" +
          terms("nw").map((term) => `        ${term},\n`).join("") +
          "    )\n    .to_native()\n)\n",
      );
    });

    it("writes a rank, a float's NaN and infinities not ranked, for pandas", () => {
      expect(code(query, [], "pandas", { filters, spec })).toBe(
        "import numpy as np\n\ndf[\n" +
          '    (df["num"].where(np.isfinite(df["num"])).rank(method="min", ascending=False) <= 3)\n' +
          '    & (df["t"].rank(method="min") <= 1)\n' +
          '    & ((df["i"].astype("float64").rank(method="min", ascending=False) <= 2) | ~(df["num"].where(np.isfinite(df["num"])).rank(method="min") <= 10))\n' +
          "]\n",
      );
    });

    it("keeps pandas' nullable ranks from being missing", () => {
      // (A missing value ranks as `pd.NA`, which `~` would keep, and the mask then drop, and
      // before pandas 3 a nullable number's is ranked: a numpy float's NaN isn't)
      const not: FilterQuery = { and: [{ not: { col: "i", op: "top_n", value: 1 } }] };
      expect(code(not, [], "pandas", { filters, spec })).toBe('df[\n    ~(df["i"].astype("float64").rank(method="min", ascending=False) <= 1)\n]\n');
      expect(code(not, [], "polars", { filters, spec })).toContain('~(pl.col("i").rank("min", descending=True) <= 1).fill_null(False),');
      const float = { ...spec, columns: { ...spec.columns, num: column("float", null, true) } };
      expect(code({ and: [{ col: "num", op: "top_n", value: 1 }] }, [], "pandas", { filters, spec: float })).toBe(
        'import numpy as np\n\ndf[\n    df["num"].astype("float64").where(np.isfinite(df["num"])).rank(method="min", ascending=False) <= 1\n]\n',
      );
      // (Another nullable dtype's rank is filled; a numpy integer's needn't be)
      const other = { ...spec, columns: { ...spec.columns, i: column("datetime", null, true), t: column("integer") } };
      const both: FilterQuery = { and: [{ col: "i", op: "top_n", value: 1 }, { col: "t", op: "bottom_n", value: 1 }] };
      expect(code(both, [], "pandas", { filters, spec: other })).toBe(
        'df[\n    ((df["i"].rank(method="min", ascending=False) <= 1).fillna(False))\n    & (df["t"].rank(method="min") <= 1)\n]\n',
      );
    });
  });

  describe("of a view grouped by a column", () => {
    const by = (...keys: string[]) => keys.map((key) => ({ column: key.replace(/^-/, ""), descending: key.startsWith("-") }));

    it("sorts by the column first, as the groups are laid out, then by the sort", () => {
      expect(code(null, [], "pandas", { groupBy: "few" })).toBe(
        'df.sort_values(["few"], ascending=[True], na_position="last", kind="stable")\n',
      );
      expect(code(null, by("-num", "name"), "polars", { groupBy: "few" })).toBe(
        "import polars as pl\n\n" +
          'df.sort(["few", "num", "name"], descending=[False, True, False], nulls_last=True, maintain_order=True)\n',
      );
    });

    it("sorts by the column once, descending if the view sorts by it so", () => {
      expect(code(null, by("name", "-few"), "pandas", { groupBy: "few" })).toBe(
        'df.sort_values(["few", "name"], ascending=[False, True], na_position="last", kind="stable")\n',
      );
      // (A float's NaN first, descending, as the groups have it with Narwhals too)
      expect(code(null, by("-num"), "narwhals", { groupBy: "num" })).toBe(
        "import narwhals as nw\n\n" +
          "(\n" +
          "    nw.from_native(df)\n" +
          '    .with_row_index("_row")\n' +
          '    .with_columns((nw.col("num").is_nan() & ~nw.col("num").is_null()).fill_null(False).alias("_nan_num"))\n' +
          '    .sort(["_nan_num", "num", "_row"], descending=[True, True, False], nulls_last=True)\n' +
          '    .drop(["_row", "_nan_num"])\n' +
          "    .to_native()\n" +
          ")\n",
      );
    });
  });

  it("writes column names as Python strings", () => {
    const filters: FilterSpec[] = [{ column: 'Name "of" town', type: "text", values: null }];
    const spec: CodeSpec = { backend: "polars", columns: { 'Name "of" town': column("string") } };
    const query: FilterQuery = { and: [{ col: 'Name "of" town', op: "contains", value: "Côte" }] };
    expect(code(query, [{ column: 'Name "of" town', descending: false }], "polars", { filters, spec })).toBe(
      "import polars as pl\n\n" +
        "df.filter(\n" +
        '    pl.col("Name \\"of\\" town").str.to_lowercase().str.contains("côte", literal=True),\n' +
        ').sort(["Name \\"of\\" town"], descending=[False], nulls_last=True, maintain_order=True)\n',
    );
  });
});
