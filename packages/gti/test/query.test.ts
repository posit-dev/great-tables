import { describe, expect, it } from "vitest";
import { ColumnFilter, type FilterClause, type FilterQuery } from "../src/filter";
import {
  aliasOf,
  formatQuery,
  labelAliases,
  parseQuery,
  type QuerySyntaxError,
  queryAliases,
  queryContext,
  queryProblem,
  readQuery,
  typedLabel,
} from "../src/query";

const error = (text: string) => {
  try {
    parseQuery(text);
  } catch (err) {
    expect(err).toBeInstanceOf(SyntaxError);
    return (err as Error).message;
  }
  throw new Error(`${JSON.stringify(text)} parsed`);
};

it("preserves large integer facet tokens only for numeric columns", () => {
  const id = "1750000000000000001";
  expect(formatQuery({ and: [{ col: "x", op: "in", value: [1.0000000000000001e18] }] }))
    .toBe("x in (1000000000000000128)");
  const spec = {
    columns: [{ id: "id", kind: "number" }, { id: "text", kind: "string" }],
    filters: [{ column: "id", values: [id] }, { column: "text", values: [id] }],
  } as import("../src/spec").Spec;
  expect(parseQuery(`id in (${id}) and text in (${id})`, spec)).toEqual({
    and: [{ col: "id", op: "in", value: [id] }, { col: "text", op: "in", value: [Number(id)] }],
  });
});

describe("parseQuery", () => {
  it("reads every kind of clause, joined by and", () => {
    expect(
      parseQuery('population_2021 >= 10000 and status in ("single-tier", "city") and name contains "cote" and x <= -1.5e3'),
    ).toEqual({
      and: [
        { col: "population_2021", op: "gte", value: 10000 },
        { col: "status", op: "in", value: ["single-tier", "city"] },
        { col: "name", op: "contains", value: "cote" },
        { col: "x", op: "lte", value: -1500 },
      ],
    });
  });

  it("reads no query from empty text", () => {
    expect(parseQuery("")).toBeNull();
    expect(parseQuery(" \t\n ")).toBeNull();
  });

  it("reads keywords in any case, and any spacing", () => {
    expect(parseQuery('a IN(1,TRUE , False,NULL)AND b Contains"x"')).toEqual({
      and: [
        { col: "a", op: "in", value: [1, true, false, null] },
        { col: "b", op: "contains", value: "x" },
      ],
    });
  });

  it("reads any column name in backticks, with backticks doubled", () => {
    expect(parseQuery('`Name of town` contains "x" and `a``b` >= 1 and `` <= 2 and `and` in (null)')).toEqual({
      and: [
        { col: "Name of town", op: "contains", value: "x" },
        { col: "a`b", op: "gte", value: 1 },
        { col: "", op: "lte", value: 2 },
        { col: "and", op: "in", value: [null] },
      ],
    });
    // (Keywords are column names where a column goes)
    expect(parseQuery("in in (1)")).toEqual({ and: [{ col: "in", op: "in", value: [1] }] });
  });

  it("reads dates as bounds, as strings", () => {
    expect(parseQuery('d >= "2015-06-15" and d <= "2015-06-15T09:30"')).toEqual({
      and: [
        { col: "d", op: "gte", value: "2015-06-15" },
        { col: "d", op: "lte", value: "2015-06-15T09:30" },
      ],
    });
  });

  it("reads strings as JSON does", () => {
    expect(parseQuery(String.raw`a contains "q\"\\\/\b\f\n\r\té😀 Côté"`)).toEqual({
      and: [{ col: "a", op: "contains", value: 'q"\\/\b\f\n\r\té😀 Côté' }],
    });
  });

  it("doesn't check what the clauses mean", () => {
    // (The table does that, or Great Tables)
    expect(parseQuery('a >= 1 and a >= 2 and b contains ""')?.and).toHaveLength(3);
  });

  it("says what's wrong, and where", () => {
    expect(error("a")).toBe('expected "contains", "matches", "in", "not", ">=", "<=", ">", "<", "top", "bottom" or "is", at the end');
    expect(error("a = 1")).toBe('expected "contains", "matches", "in", "not", ">=", "<=", ">", "<", "top", "bottom" or "is", at character 3');
    expect(error(">= 1")).toBe("expected a column name, at character 1");
    expect(error("a >= x")).toBe("expected a number, or a date in double quotes, at character 6");
    expect(error("a >= (")).toBe("expected a number, or a date in double quotes, at character 6");
    expect(error("a contains x")).toBe("expected a string in double quotes, at character 12");
    expect(error("a in 1")).toBe('expected "(", at character 6');
    expect(error("a in ()")).toBe(
      "expected a value: a string in double quotes, a number, true, false or null, at character 7",
    );
    expect(error("a in (1 2)")).toBe('expected "," or ")", at character 9');
    expect(error("a in (1,")).toBe(
      "expected a value: a string in double quotes, a number, true, false or null, at the end",
    );
    expect(error("a >= 1 b")).toBe('expected "and", "or" or the end of the query, at character 8');
    expect(error("a >= 1 and")).toBe("expected a column name, at the end");
    expect(error("a >= 1e999")).toBe("the number 1e999 is too large, at character 6");
    expect(error('a contains "x')).toBe("a string must end with a double quote (with escapes as in JSON), at character 12");
    expect(error('a contains "\\x"')).toBe(
      "a string must end with a double quote (with escapes as in JSON), at character 12",
    );
    expect(error("`a")).toBe("a column name in backticks must end with a backtick, at the end");
    // (Numbers as JSON has them)
    expect(error("a >= .5")).toBe("expected a number, or a date in double quotes, at character 6");
    expect(error("a >= 01")).toBe('expected "and", "or" or the end of the query, at character 7');
  });

  it("counts characters, not UTF-16 code units", () => {
    expect(error('`😀` contains "😀" x')).toBe('expected "and", "or" or the end of the query, at character 18');
  });
});

describe("parseQuery, with or, not and parentheses", () => {
  const a = { col: "a", op: "gte", value: 1 } as const;
  const b = { col: "b", op: "gte", value: 2 } as const;
  const c = { col: "c", op: "contains", value: "x" } as const;

  it("binds not tighter than and, and and tighter than or", () => {
    expect(parseQuery('a >= 1 or b >= 2 and not c contains "x"')).toEqual({
      and: [{ or: [a, { and: [b, { not: c }] }] }],
    });
    expect(parseQuery('not a >= 1 and b >= 2 OR c contains "x"')).toEqual({
      and: [{ or: [{ and: [{ not: a }, b] }, c] }],
    });
  });

  it("groups in parentheses, splicing a group into one of its kind", () => {
    expect(parseQuery('(a >= 1 or b >= 2) and c contains "x"')).toEqual({ and: [{ or: [a, b] }, c] });
    expect(parseQuery('a >= 1 or (b >= 2 or c contains "x")')).toEqual({ and: [{ or: [a, b, c] }] });
    expect(parseQuery('(a >= 1 and b >= 2) and (c contains "x")')).toEqual({ and: [a, b, c] });
    expect(parseQuery("((a >= 1))")).toEqual({ and: [a] });
    expect(parseQuery("not (a >= 1 and b >= 2)")).toEqual({ and: [{ not: { and: [a, b] } }] });
    expect(parseQuery("not not a >= 1")).toEqual({ and: [{ not: { not: a } }] });
  });

  it("reads not before an op as a column's name", () => {
    expect(parseQuery("not >= 1")).toEqual({ and: [{ col: "not", op: "gte", value: 1 }] });
    expect(parseQuery('NOT contains "x" or not in (1)')).toEqual({
      and: [{ or: [{ col: "NOT", op: "contains", value: "x" }, { col: "not", op: "in", value: [1] }] }],
    });
    expect(parseQuery("not not <= 1")).toEqual({ and: [{ not: { col: "not", op: "lte", value: 1 } }] });
    expect(parseQuery("or >= 1 or and >= 2")).toEqual({
      and: [{ or: [{ col: "or", op: "gte", value: 1 }, { col: "and", op: "gte", value: 2 }] }],
    });
  });

  it("says what's wrong, and where", () => {
    expect(error("(a >= 1")).toBe('expected "and", "or" or ")", at the end');
    expect(error("(a >= 1 b")).toBe('expected "and", "or" or ")", at character 9');
    expect(error("a >= 1)")).toBe('expected "and", "or" or the end of the query, at character 7');
    expect(error("()")).toBe("expected a column name, at character 2");
    expect(error("not")).toBe("expected a column name, at the end");
    expect(error("a >= 1 or")).toBe("expected a column name, at the end");
    expect(error("a >= 1 or not")).toBe("expected a column name, at the end");
    expect(error('not "x')).toBe("a string must end with a double quote (with escapes as in JSON), at character 5");
  });
});

describe("formatQuery", () => {
  it("writes a query as text", () => {
    expect(
      formatQuery({
        and: [
          { col: "population_2021", op: "gte", value: 10000 },
          { col: "status", op: "in", value: ["single-tier", null, true, 1.5] },
          { col: "Name of town", op: "contains", value: 'a "b"' },
          { col: "a`b", op: "lte", value: -0.25 },
        ],
      }),
    ).toBe(
      'population_2021 >= 10000 and status in ("single-tier", null, true, 1.5) and `Name of town` contains "a \\"b\\"" and `a``b` <= -0.25',
    );
    expect(formatQuery(null)).toBe("");
  });

  it("writes groups with the parentheses they need", () => {
    const a: FilterClause = { col: "a", op: "gte", value: 1 };
    const b: FilterClause = { col: "b", op: "in", value: [2] };
    const c: FilterClause = { col: "c", op: "contains", value: "x" };
    expect(formatQuery({ and: [{ or: [a, { and: [b, c] }] }] })).toBe('a >= 1 or b in (2) and c contains "x"');
    expect(formatQuery({ and: [a, { or: [b, c] }] })).toBe('a >= 1 and (b in (2) or c contains "x")');
    expect(formatQuery({ and: [{ not: { or: [a, b] } }] })).toBe("not (a >= 1 or b in (2))");
    expect(formatQuery({ and: [{ not: { and: [a, b] } }, c] })).toBe('not (a >= 1 and b in (2)) and c contains "x"');
    expect(formatQuery({ and: [{ not: { not: a } }] })).toBe("not not a >= 1");
    // (A column named as a keyword that goes after a column, in backticks)
    expect(formatQuery({ and: [{ col: "in", op: "in", value: [1] }, { col: "Contains", op: "gte", value: 1 }] })).toBe(
      "`in` in (1) and `Contains` >= 1",
    );
  });

  it("writes what parseQuery reads back", () => {
    const queries: FilterQuery[] = [
      { and: [{ col: "", op: "contains", value: "" }] },
      { and: [{ col: "``", op: "in", value: ["\n", "\u0000", "é", 1e21, 5e-7] }] },
      { and: [{ col: "1a", op: "gte", value: -1 }, { col: "_", op: "lte", value: 0 }] },
      { and: [{ col: "and", op: "in", value: [false] }] },
      { and: [{ col: "d", op: "gte", value: "2015-06-15" }, { col: "d", op: "lte", value: "2015-06-15T09:30:00.5" }] },
      { and: [{ col: "in", op: "in", value: [1] }, { not: { col: "contains", op: "contains", value: "x" } }] },
      { and: [{ not: { col: "not", op: "gte", value: 1 } }, { or: [{ col: "or", op: "lte", value: 1 }, { col: "and", op: "in", value: [null] }] }] },
      {
        and: [
          { col: "a", op: "gte", value: 1 },
          { or: [{ and: [{ col: "b", op: "in", value: [1] }, { not: { or: [{ col: "c", op: "lte", value: 2 }, { not: { col: "d", op: "contains", value: "y" } }] } }] }, { col: "e", op: "gte", value: 3 }] },
          { not: { and: [{ col: "f", op: "gte", value: 0 }, { col: "g", op: "lte", value: 0 }] } },
        ],
      },
      { and: [{ or: [{ col: "a", op: "gte", value: 1 }, { col: "b", op: "gte", value: 2 }] }] },
    ];
    for (const query of queries) {
      expect(parseQuery(formatQuery(query))).toEqual(query);
    }
  });
});

describe("syntax errors", () => {
  const where = (text: string) => {
    try {
      parseQuery(text);
    } catch (err) {
      const { from, to } = err as QuerySyntaxError;
      return text.slice(from, to);
    }
    throw new Error(`${JSON.stringify(text)} parsed`);
  };

  it("say where the token that's wrong is, to mark it", () => {
    expect(where("a >= x")).toBe("x");
    expect(where("a in (1, ) ")).toBe(")");
    expect(where('a contains "x" b')).toBe("b");
    expect(where('(a contains "x" b')).toBe("b");
    expect(where('a contains "x')).toBe('"');
    expect(where("a >= 1e999")).toBe("1e999");
    expect(where("😀 >= 1")).toBe("😀");
    // (Nothing, for one at the end)
    expect(where("a >= ")).toBe("");
    expect(where("`a")).toBe("");
  });
});

describe("readQuery", () => {
  const roles = (text: string) => readQuery(text).parts.map((part) => [part.text, part.role]);

  it("says what each part of a query is", () => {
    expect(roles('`a b` in ("x", null) and c >= -1 AND d contains "y"')).toEqual([
      ["`a b`", "column"],
      ["in", "keyword"],
      ["(", "punct"],
      ['"x"', "string"],
      [",", "punct"],
      ["null", "literal"],
      [")", "punct"],
      ["and", "keyword"],
      ["c", "column"],
      [">=", "keyword"],
      ["-1", "number"],
      ["AND", "keyword"],
      ["d", "column"],
      ["contains", "keyword"],
      ['"y"', "string"],
    ]);
    expect(roles('d >= "2015-06-15"')).toEqual([
      ["d", "column"],
      [">=", "keyword"],
      ['"2015-06-15"', "string"],
    ]);
  });

  it("reads strings and names in backticks being typed", () => {
    expect(roles('a contains "x y')).toEqual([
      ["a", "column"],
      ["contains", "keyword"],
      ['"x y', "string"],
    ]);
    const { parts } = readQuery("`a ``b");
    expect(parts.map((part) => [part.text, part.open])).toEqual([["`a ``b", true]]);
  });

  it("reads on from an and, past what doesn't fit", () => {
    expect(roles("a >= x and b >= 1")).toEqual([
      ["a", "column"],
      [">=", "keyword"],
      ["x", null],
      ["and", "keyword"],
      ["b", "column"],
      [">=", "keyword"],
      ["1", "number"],
    ]);
  });

  it("says where each clause is", () => {
    const text = 'a in (1, 2) and  b contains "and" and c <= 3';
    expect(readQuery(text).clauses.map(([from, to]) => text.slice(from, to))).toEqual([
      "a in (1, 2)",
      'b contains "and"',
      "c <= 3",
    ]);
  });

  it("reads groups, and not before an op as a column", () => {
    expect(roles("not (a >= 1 or b in (2)) and c >= 3")).toEqual([
      ["not", "keyword"],
      ["(", "punct"],
      ["a", "column"],
      [">=", "keyword"],
      ["1", "number"],
      ["or", "keyword"],
      ["b", "column"],
      ["in", "keyword"],
      ["(", "punct"],
      ["2", "number"],
      [")", "punct"],
      [")", "punct"],
      ["and", "keyword"],
      ["c", "column"],
      [">=", "keyword"],
      ["3", "number"],
    ]);
    expect(roles("not not in (1)")).toEqual([
      ["not", "keyword"],
      ["not", "column"],
      ["in", "keyword"],
      ["(", "punct"],
      ["1", "number"],
      [")", "punct"],
    ]);
    // (A ")" without a group to close doesn't fit)
    expect(roles("a >= 1)")).toEqual([
      ["a", "column"],
      [">=", "keyword"],
      ["1", "number"],
      [")", null],
    ]);
  });

  it("reads on from an or, past what doesn't fit, and says where each clause in a group is", () => {
    expect(roles("a >= x or b >= 1").map(([, role]) => role)).toEqual(["column", "keyword", null, "keyword", "column", "keyword", "number"]);
    const text = '(a in (1) or not b <= 2) and c contains "or"';
    expect(readQuery(text).clauses.map(([from, to]) => text.slice(from, to))).toEqual([
      "a in (1)",
      "b <= 2",
      'c contains "or"',
    ]);
    expect(readQuery("not >= 1").clauses).toEqual([[0, 8]]);
  });
});

describe("queryContext", () => {
  // (The caret at the `|`)
  const at = (text: string) => {
    const caret = text.indexOf("|");
    const { expect, col, values, prefix, from, to, depth } = queryContext(text.replace("|", ""), caret);
    return { expect, col, values, prefix, from, to, depth };
  };

  it("says what goes at the caret", () => {
    expect(at("|")).toMatchObject({ expect: "column", prefix: "" });
    expect(at("pop|")).toMatchObject({ expect: "column", prefix: "pop", from: 0, to: 3 });
    expect(at("po|p")).toMatchObject({ expect: "column", prefix: "po", from: 0, to: 3 });
    expect(at("`Name o|")).toMatchObject({ expect: "column", prefix: "`Name o" });
    expect(at("pop |")).toMatchObject({ expect: "op", col: "pop", prefix: "" });
    expect(at("`a``b` co|")).toMatchObject({ expect: "op", col: "a`b", prefix: "co" });
    expect(at("pop >|")).toMatchObject({ expect: "op", col: "pop", prefix: ">" });
    expect(at("pop >= |")).toMatchObject({ expect: "bound" });
    expect(at('d >= "2015|"')).toMatchObject({ expect: "bound", col: "d", prefix: '"2015', from: 5, to: 11 });
    expect(at("s in |")).toMatchObject({ expect: "(" });
    expect(at("s in (|")).toMatchObject({ expect: "value", col: "s", values: [] });
    expect(at('s in ("a", nu|')).toMatchObject({ expect: "value", col: "s", values: ["a"], prefix: "nu" });
    expect(at('s in ("a", "b|')).toMatchObject({ expect: "value", values: ["a"], prefix: '"b' });
    expect(at('s in ("a"|')).toMatchObject({ expect: "value", values: [], prefix: '"a"' });
    expect(at('s in ("a" |')).toMatchObject({ expect: ",)", values: ["a"] });
    expect(at("s in (1) |")).toMatchObject({ expect: "and" });
    expect(at("s in (1) an|")).toMatchObject({ expect: "and", prefix: "an" });
    expect(at("s in (1) and |")).toMatchObject({ expect: "column" });
    // (Before the rest of the text)
    expect(at("s |in (1)")).toMatchObject({ expect: "op", prefix: "", from: 2, to: 2 });
  });

  it("says nothing goes inside a number, or where the text doesn't fit", () => {
    expect(at("pop >= 1|0").expect).toBeNull();
    expect(at("pop >= 10|").expect).toBe("and");
    expect(at("pop = |").expect).toBeNull();
    expect(at("pop = 1 and |").expect).toBe("column");
  });

  it("says what goes in and after a group", () => {
    expect(at("(|")).toMatchObject({ expect: "column", depth: 1 });
    expect(at("not |")).toMatchObject({ expect: "column", depth: 0 });
    expect(at("not (not |")).toMatchObject({ expect: "column", depth: 1 });
    expect(at("not >|")).toMatchObject({ expect: "op", col: "not", prefix: ">" });
    expect(at("(a >= 1 |")).toMatchObject({ expect: "and", depth: 1 });
    expect(at("(a >= 1) |")).toMatchObject({ expect: "and", depth: 0 });
    expect(at("a >= 1 o|")).toMatchObject({ expect: "and", prefix: "o" });
    expect(at("a >= 1 or |")).toMatchObject({ expect: "column" });
  });
});

describe("queryProblem", () => {
  const filters = [
    new ColumnFilter({ column: "x", type: "range", values: [5, 10, 20] }, 1, []),
    new ColumnFilter({ column: "y", type: "facet", values: ["a", "b", 1] }, 2, []),
    new ColumnFilter({ column: "z z", type: "text", values: null }, 3, []),
    new ColumnFilter({ column: "d", type: "date", values: ["2015-06-15"] }, 4, [], null, "date"),
    new ColumnFilter({ column: "t", type: "date", values: ["2015-06-15T09:30:00"] }, 5, [], null, "datetime"),
    new ColumnFilter({ column: "b", type: "bool", values: [false, true] }, 6, []),
  ];
  const problem = (text: string) => queryProblem(filters, parseQuery(text));

  it("finds the first clause the filters can't have, and says why", () => {
    expect(problem('x >= 1 and y in ("a", null, 1) and `z z` contains "q"')).toBeNull();
    expect(problem("")).toBeNull();
    expect(problem('x >= 1 and w contains "a"')).toEqual({ clause: 1, message: "w isn't a column with a filter" });
    expect(problem("x in (1)")).toEqual({ clause: 0, message: "x has a range filter: use >=, <=, >, <, top or bottom" });
    expect(problem("`z z` >= 1")).toEqual({ clause: 0, message: "`z z` has a text filter: use contains or matches" });
    expect(problem('y contains "a"')).toEqual({ clause: 0, message: "y has a facet filter: use in" });
    expect(problem("x >= 1 and x <= 2 and x >= 3")).toEqual({ clause: 2, message: "x has more than one >= clause" });
    expect(problem('y in ("a", "1")')).toEqual({ clause: 0, message: '"1" isn\'t a value of y' });
  });

  it("checks a range's bounds are numbers, and a date filter's dates", () => {
    expect(problem('d >= "2015-01-01" and t <= "2016-01-01" and t >= "2015-01-01T09:30:00.123456"')).toBeNull();
    expect(problem('x >= "5"')).toEqual({ clause: 0, message: "x has a range filter: give a number" });
    expect(problem("d >= 2015")).toEqual({ clause: 0, message: 'd has a date filter: give a date in double quotes ("YYYY-MM-DD")' });
    expect(problem('d in ("2015-06-15")')).toEqual({ clause: 0, message: "d has a date filter: use >=, <=, >, <, top or bottom" });
    expect(problem('d <= "2015-06-15T09:30"')).toEqual({
      clause: 0,
      message: '"2015-06-15T09:30" isn\'t a date ("YYYY-MM-DD"), and d has dates without times',
    });
    expect(problem('t <= "June 15"')).toEqual({
      clause: 0,
      message: '"June 15" isn\'t a date ("YYYY-MM-DD") or date and time ("YYYY-MM-DDTHH:MM:SS")',
    });
  });

  it("takes one value of a bool filter", () => {
    expect(problem("b in (true) and x >= 1")).toBeNull();
    expect(problem("b in (null)")).toBeNull();
    expect(problem("b in (true, false)")).toEqual({ clause: 0, message: "b has a bool filter: give one value, true, false or null" });
    expect(problem('b in ("true")')).toEqual({ clause: 0, message: '"true" isn\'t a value of b' });
    expect(problem("b >= 1")).toEqual({ clause: 0, message: "b has a bool filter: use in" });
  });
  it("checks the clauses in groups, each and on its own", () => {
    expect(problem('x >= 1 or w contains "a"')).toEqual({ clause: 1, message: "w isn't a column with a filter" });
    expect(problem('(x >= 1 and x >= 2) or y in ("a")')).toEqual({ clause: 1, message: "x has more than one >= clause" });
    expect(problem("x >= 1 or x >= 2")).toBeNull();
    expect(problem('x >= 1 and (x >= 2 or y in ("a"))')).toBeNull();
    expect(problem("x >= 1 and not x >= 2")).toBeNull();
    // (An and in parentheses at the top is the query's)
    expect(problem("x >= 1 and (x <= 5 and x >= 2)")).toEqual({ clause: 2, message: "x has more than one >= clause" });
    expect(problem('not y in ("c")')).toEqual({ clause: 0, message: '"c" isn\'t a value of y' });
    expect(problem("not b in (true, false)")).toEqual({ clause: 0, message: "b has a bool filter: give one value, true, false or null" });
  });

  it("takes blank text only outside a group (where it keeps every row)", () => {
    expect(problem('`z z` contains " "')).toBeNull();
    expect(problem('x >= 1 or `z z` contains ""')).toEqual({ clause: 1, message: '`z z` needs text to look for, in an "or" or a "not"' });
    expect(problem('not `z z` contains " "')).toEqual({ clause: 0, message: '`z z` needs text to look for, in an "or" or a "not"' });
  });
});

describe("columns' labels", () => {
  it("are typed as their letters and digits, folded, joined by underscores", () => {
    expect(typedLabel("MPG City")).toBe("mpg_city");
    expect(typedLabel("Temp. (°C)")).toBe("temp_c");
    expect(typedLabel("País de origen")).toBe("pais_de_origen");
    expect(typedLabel("already_a_name")).toBe("already_a_name");
    // (Not one with none, whose first is a digit, or that's the query's own word)
    expect(typedLabel("%")).toBe("");
    expect(typedLabel("2nd place")).toBe("");
    expect(typedLabel("Top")).toBe("");
    expect(typedLabel("Or")).toBe("");
  });

  it("are their columns, as they are and typed, unless they're a name or shared", () => {
    const aliases = labelAliases([
      ["ctry", "Country"],
      ["mpg_c", "MPG City"],
      ["a", "Total"],
      ["b", "Total"],
      ["c", "a"],
      ["d", "d"],
    ]);
    expect(Object.fromEntries(aliases)).toEqual({ Country: "ctry", country: "ctry", "MPG City": "mpg_c", mpg_city: "mpg_c" });
    expect(aliasOf("Country", aliases)).toBe("ctry");
    expect(aliasOf("COUNTRY", aliases)).toBe("ctry");
    expect(aliasOf("mpg city", aliases)).toBe("mpg_c");
    expect(aliasOf("Total", aliases)).toBeUndefined();
    expect(aliasOf("a", aliases)).toBeUndefined();
  });

  it("are found in a query's text, ending within a span, but not as they're typed in backticks", () => {
    const names = new Set(["ctry", "mpg_c", "country"]);
    const aliases = labelAliases([
      ["ctry", "Country"],
      ["mpg_c", "MPG City"],
    ]);
    expect(queryAliases('mpg_city >= 20 and `MPG City` <= 30 and ctry in ("a")', names, aliases)).toEqual([
      { from: 0, to: 8, label: "mpg_city", column: "mpg_c" },
      { from: 19, to: 29, label: "MPG City", column: "mpg_c" },
    ]);
    // (A name is that column)
    expect(queryAliases('country in ("a")', names, aliases)).toEqual([]);
    expect(queryAliases("mpg_city >= 20 and `MPG City", names, aliases)).toEqual([
      { from: 0, to: 8, label: "mpg_city", column: "mpg_c" },
    ]);
    expect(queryAliases("mpg_city >= 20 and `MPG City` <= 30", names, aliases, 9)).toEqual([
      { from: 19, to: 29, label: "MPG City", column: "mpg_c" },
    ]);
    expect(queryAliases("mpg_city >= 20", names, aliases, 0, 7)).toEqual([]);
  });

  it("say which columns a label is, as a problem", () => {
    const filters = [
      new ColumnFilter({ column: "a", type: "range", values: [1, 2] }, 1, []),
      new ColumnFilter({ column: "b", type: "range", values: [1, 2] }, 2, []),
      new ColumnFilter({ column: "c c", type: "range", values: [1, 2] }, 3, []),
    ];
    const labels = new Map([
      ["a", "Total"],
      ["b", "Total"],
      ["c c", "Grand total"],
    ]);
    const problem = (text: string) => queryProblem(filters, parseQuery(text), labels);
    expect(problem("total >= 1")).toEqual({ clause: 0, message: "total is the label of a and b: use one of their names" });
    expect(problem("`Grand Total` >= 1")).toEqual({
      clause: 0,
      message: "`Grand Total` is the label of `c c`: use its name",
    });
    expect(problem("sum >= 1")).toEqual({ clause: 0, message: "sum isn't a column with a filter" });
    expect(queryProblem(filters, parseQuery("total >= 1"))).toEqual({ clause: 0, message: "total isn't a column with a filter" });
  });
});

describe("is null", () => {
  const x = { col: "x", op: "is_null" } as const;

  it("reads is null, and is not null as not and that", () => {
    expect(parseQuery("x is null")).toEqual({ and: [x] });
    expect(parseQuery("x IS NOT NULL and `a b` is null")).toEqual({ and: [{ not: x }, { col: "a b", op: "is_null" }] });
    expect(parseQuery("not x is null")).toEqual({ and: [{ not: x }] });
    expect(parseQuery("not x is not null or y >= 1")).toEqual({
      and: [{ or: [{ not: { not: x } }, { col: "y", op: "gte", value: 1 }] }],
    });
    // (`not` before `is` is a column's name, and `is` where a column goes is one)
    expect(parseQuery("not is null")).toEqual({ and: [{ col: "not", op: "is_null" }] });
    expect(parseQuery("is is not null")).toEqual({ and: [{ not: { col: "is", op: "is_null" } }] });
    expect(parseQuery("null is null")).toEqual({ and: [{ col: "null", op: "is_null" }] });
  });

  it("says what's wrong, and where", () => {
    expect(error("x is")).toBe('expected "null" or "not null", at the end');
    expect(error("x is nul")).toBe('expected "null" or "not null", at character 6');
    expect(error("x is not")).toBe('expected "null", at the end');
    expect(error("x is not not null")).toBe('expected "null", at character 10');
    expect(error("x is null null")).toBe('expected "and", "or" or the end of the query, at character 11');
  });

  it("writes is not null for not and an is null clause", () => {
    expect(formatQuery({ and: [x] })).toBe("x is null");
    expect(formatQuery({ and: [{ not: x }, { col: "y", op: "gte", value: 1 }] })).toBe("x is not null and y >= 1");
    expect(formatQuery({ and: [{ or: [{ not: x }, { not: { not: x } }] }] })).toBe("x is not null or not x is not null");
    expect(formatQuery({ and: [{ not: { or: [x, { col: "is", op: "is_null" }] } }] })).toBe("not (x is null or `is` is null)");
    const queries: FilterQuery[] = [
      { and: [x, { not: x }] },
      { and: [{ col: "is", op: "is_null" }, { not: { col: "not", op: "is_null" } }] },
      { and: [{ or: [{ and: [x, { col: "y", op: "in", value: [null] }] }, { not: { not: x } }] }] },
    ];
    for (const query of queries) {
      expect(parseQuery(formatQuery(query))).toEqual(query);
    }
  });

  it("says what each part is, where the clauses are, and what goes at the caret", () => {
    const roles = (text: string) => readQuery(text).parts.map((part) => [part.text, part.role]);
    expect(roles("x is not null and not is null")).toEqual([
      ["x", "column"],
      ["is", "keyword"],
      ["not", "keyword"],
      ["null", "literal"],
      ["and", "keyword"],
      ["not", "column"],
      ["is", "keyword"],
      ["null", "literal"],
    ]);
    expect(roles("x is true").map(([, role]) => role)).toEqual(["column", "keyword", null]);
    expect(roles("x is not not").map(([, role]) => role)).toEqual(["column", "keyword", "keyword", null]);
    const text = "x is null or y is not null";
    expect(readQuery(text).clauses.map(([from, to]) => text.slice(from, to))).toEqual(["x is null", "y is not null"]);
    const at = (typed: string) => queryContext(typed.replace("|", ""), typed.indexOf("|"));
    expect(at("x is |")).toMatchObject({ expect: "is", col: "x" });
    expect(at("x is n|")).toMatchObject({ expect: "is", prefix: "n" });
    expect(at("x is not |")).toMatchObject({ expect: "null", col: "x" });
    expect(at("x is null |")).toMatchObject({ expect: "and" });
    expect(at("not i|")).toMatchObject({ expect: "column", prefix: "i" });
  });

  it("is a problem only off a column with a filter, or twice in an and", () => {
    const filters = [
      new ColumnFilter({ column: "x", type: "range", values: [5] }, 1, []),
      new ColumnFilter({ column: "y", type: "text", values: null }, 2, []),
      new ColumnFilter({ column: "b", type: "bool", values: [true] }, 3, []),
    ];
    const problem = (text: string) => queryProblem(filters, parseQuery(text));
    expect(problem("x is null and y is not null and b is null and x >= 5")).toBeNull();
    expect(problem("x is not null and x is not null")).toBeNull();
    expect(problem("w is null")).toEqual({ clause: 0, message: "w isn't a column with a filter" });
    expect(problem("y is null and x >= 1 and y is null")).toEqual({ clause: 2, message: "y has more than one is null clause" });
    expect(problem("y is null or y is null")).toBeNull();
  });
});

describe("matches", () => {
  const where = (text: string) => {
    try {
      parseQuery(text);
    } catch (err) {
      const { from, to } = err as QuerySyntaxError;
      return text.slice(from, to);
    }
    throw new Error(`${JSON.stringify(text)} parsed`);
  };

  it("reads a pattern between slashes, with the flag i as (?i)", () => {
    expect(parseQuery("name matches /^st\\./ and `a b` MATCHES /x/i")).toEqual({
      and: [
        { col: "name", op: "matches", value: "^st\\." },
        { col: "a b", op: "matches", value: "(?i)x" },
      ],
    });
    // (A slash in a class needn't be escaped, and an escaped one is the slash)
    expect(parseQuery("a matches /[/]\\/\\\\/")).toEqual({ and: [{ col: "a", op: "matches", value: "[/]/\\\\" }] });
    expect(parseQuery("(a matches /\\)/ )")).toEqual({ and: [{ col: "a", op: "matches", value: "\\)" }] });
    expect(parseQuery("not matches /x/")).toEqual({ and: [{ col: "not", op: "matches", value: "x" }] });
    expect(parseQuery("not a matches /x/")).toEqual({ and: [{ not: { col: "a", op: "matches", value: "x" } }] });
  });

  it("says what's wrong, and where", () => {
    expect(error("a matches")).toBe("expected a pattern between slashes, as in /^st\\./, at the end");
    expect(error('a matches "x"')).toBe("expected a pattern between slashes, as in /^st\\./, at character 11");
    expect(error("a matches /x")).toBe("a pattern must end with a slash, at character 11");
    expect(error("a matches /x\ny/")).toBe("a pattern must end with a slash, at character 11");
    expect(error("a matches /x/g")).toBe('a pattern can have only the flag "i", at character 14');
    expect(error("a matches /x/ii")).toBe('a pattern can have only the flag "i", at character 14');
    expect(error("a matches //")).toBe("expected a pattern, at character 12");
    expect(error("a matches /(/")).toBe('expected ")", at character 13');
    expect(error("`😀` matches /😀)/")).toBe('")" must close a "(" (or be escaped: "\\)"), at character 15');
    expect(error("a matches /(?i)x/")).toBe(
      '"(?" must be "(?:" (a pattern can\'t have lookarounds, named groups or flags), at character 12',
    );
    // (A pattern is read wherever it is)
    expect(error("a >= 1/2")).toBe("a pattern must end with a slash, at character 7");
    expect(error("a contains /x/")).toBe("expected a string in double quotes, at character 12");
    expect(where("a matches /x")).toBe("/");
    expect(where("a matches /x/gi")).toBe("gi");
    expect(where("a matches /a{2,1}/")).toBe("{");
    expect(where("a matches /(/")).toBe("/");
    expect(where('a matches "x"')).toBe('"x"');
  });

  it("writes a pattern between slashes, which parseQuery reads back", () => {
    const queries: FilterQuery[] = [
      { and: [{ col: "a", op: "matches", value: "^st\\." }] },
      { and: [{ col: "matches", op: "matches", value: "(?i)a/b[/]\\\\" }, { not: { col: "b", op: "matches", value: "/" } }] },
      { and: [{ or: [{ col: "a", op: "matches", value: "x" }, { col: "a", op: "contains", value: "/" }] }] },
    ];
    expect(formatQuery(queries[1] as FilterQuery)).toBe("`matches` matches /a\\/b[\\/]\\\\/i and b not matches /\\//");
    for (const query of queries) {
      expect(parseQuery(formatQuery(query))).toEqual(query);
    }
    // (A line break, which the text can't have in a pattern, as its escape)
    const lines: FilterQuery = { and: [{ col: "a", op: "matches", value: "a\n[\r]" }] };
    expect(formatQuery(lines)).toBe("a matches /a\\n[\\r]/");
    expect(parseQuery(formatQuery(lines))).toEqual({ and: [{ col: "a", op: "matches", value: "a\\n[\\r]" }] });
  });

  it("says what each part is, where the clauses are, and what goes at the caret", () => {
    const roles = (text: string) => readQuery(text).parts.map((part) => [part.text, part.role, part.open]);
    expect(roles("a matches /[/]x/i and not b matches /x")).toEqual([
      ["a", "column", false],
      ["matches", "keyword", false],
      ["/[/]x/i", "string", false],
      ["and", "keyword", false],
      ["not", "keyword", false],
      ["b", "column", false],
      ["matches", "keyword", false],
      ["/x", "string", true],
    ]);
    expect(roles("a matches x").map(([, role]) => role)).toEqual(["column", "keyword", null]);
    expect(roles("a contains /x/").map(([, role]) => role)).toEqual(["column", "keyword", null]);
    const text = "a matches /x/ or b matches /y/";
    expect(readQuery(text).clauses.map(([from, to]) => text.slice(from, to))).toEqual(["a matches /x/", "b matches /y/"]);
    const at = (typed: string) => queryContext(typed.replace("|", ""), typed.indexOf("|"));
    expect(at("a mat|")).toMatchObject({ expect: "op", prefix: "mat" });
    expect(at("a matches |")).toMatchObject({ expect: "pattern", col: "a" });
    expect(at("a matches /x|/")).toMatchObject({ expect: "pattern", prefix: "/x", from: 10, to: 13 });
    expect(at("a matches /x/ |")).toMatchObject({ expect: "and" });
  });

  it("is a problem off a text filter, or twice in an and", () => {
    const filters = [
      new ColumnFilter({ column: "x", type: "range", values: [5] }, 1, []),
      new ColumnFilter({ column: "y", type: "text", values: null }, 2, []),
    ];
    const problem = (text: string) => queryProblem(filters, parseQuery(text));
    expect(problem('y matches /a/ and y contains "b" and not y matches /c/')).toBeNull();
    expect(problem("x matches /a/")).toEqual({ clause: 0, message: "x has a range filter: use >=, <=, >, <, top or bottom" });
    expect(problem("w matches /a/")).toEqual({ clause: 0, message: "w isn't a column with a filter" });
    expect(problem("y matches /a/ and y matches /b/i")).toEqual({ clause: 1, message: "y has more than one matches clause" });
    expect(problem("y matches /a/ or y matches /b/")).toBeNull();
  });
});

describe("not in, not contains and not matches", () => {
  const x: FilterClause = { col: "x", op: "in", value: [1, null] };
  const y: FilterClause = { col: "y", op: "contains", value: "a" };
  const z: FilterClause = { col: "z", op: "matches", value: "(?i)^b" };

  it("reads them as not and the clause", () => {
    expect(parseQuery('x not in (1, null) and y NOT contains "a" or z Not Matches /^b/i')).toEqual({
      and: [{ or: [{ and: [{ not: x }, { not: y }] }, { not: z }] }],
    });
    expect(parseQuery("not x not in (1, null)")).toEqual({ and: [{ not: { not: x } }] });
    expect(parseQuery('`a b` not contains "a"')).toEqual({ and: [{ not: { ...y, col: "a b" } }] });
    // (`not` where a column goes, before an op, is still a column's name, and so are the ops)
    expect(parseQuery("not not in (1)")).toEqual({ and: [{ not: { col: "not", op: "in", value: [1] } }] });
    expect(parseQuery("in not in (1)")).toEqual({ and: [{ not: { col: "in", op: "in", value: [1] } }] });
  });

  it("says what's wrong, and where", () => {
    expect(error("x not")).toBe('expected "contains", "matches" or "in", at the end');
    expect(error("x not >= 1")).toBe('expected "contains", "matches" or "in", at character 7');
    expect(error("x not is null")).toBe('expected "contains", "matches" or "in", at character 7');
    expect(error("x not not in (1)")).toBe('expected "contains", "matches" or "in", at character 7');
    expect(error("x not in 1")).toBe('expected "(", at character 10');
    expect(error("x not contains /a/")).toBe("expected a string in double quotes, at character 16");
  });

  it("writes not and one of those clauses with not after the column, which parseQuery reads back", () => {
    expect(formatQuery({ and: [{ not: x }, { not: y }] })).toBe('x not in (1, null) and y not contains "a"');
    expect(formatQuery({ and: [{ or: [{ not: z }, { not: { not: x } }] }] })).toBe("z not matches /^b/i or not x not in (1, null)");
    expect(formatQuery({ and: [{ not: { col: "in", op: "in", value: [1] } }] })).toBe("`in` not in (1)");
    // (Not the others, or a group)
    expect(formatQuery({ and: [{ not: { col: "x", op: "gte", value: 1 } }, { not: { and: [x, y] } }] })).toBe(
      'not x >= 1 and not (x in (1, null) and y contains "a")',
    );
    const queries: FilterQuery[] = [
      { and: [{ not: x }, { not: { not: y } }, { or: [{ not: z }, { not: { col: "not", op: "in", value: [true] } }] }] },
      { and: [{ not: { col: "not", op: "contains", value: "x" } }, { not: { col: "is", op: "matches", value: "a" } }] },
    ];
    for (const query of queries) {
      expect(parseQuery(formatQuery(query))).toEqual(query);
    }
  });

  it("says what each part is, where the clauses are, and what goes at the caret", () => {
    const roles = (text: string) => readQuery(text).parts.map((part) => [part.text, part.role]);
    expect(roles('x not in (1) and not y not contains "a"')).toEqual([
      ["x", "column"],
      ["not", "keyword"],
      ["in", "keyword"],
      ["(", "punct"],
      ["1", "number"],
      [")", "punct"],
      ["and", "keyword"],
      ["not", "keyword"],
      ["y", "column"],
      ["not", "keyword"],
      ["contains", "keyword"],
      ['"a"', "string"],
    ]);
    expect(roles("x not >= 1").map(([, role]) => role)).toEqual(["column", "keyword", null, null]);
    expect(roles("x not not in (1)").map(([, role]) => role)).toEqual(["column", "keyword", null, null, null, null, null]);
    const text = "x not in (1) or y not matches /a/";
    expect(readQuery(text).clauses.map(([from, to]) => text.slice(from, to))).toEqual(["x not in (1)", "y not matches /a/"]);
    const at = (typed: string) => queryContext(typed.replace("|", ""), typed.indexOf("|"));
    expect(at("x n|")).toMatchObject({ expect: "op", col: "x", prefix: "n" });
    expect(at("x not |")).toMatchObject({ expect: "negated", col: "x", prefix: "" });
    expect(at("x not c|")).toMatchObject({ expect: "negated", col: "x", prefix: "c" });
    expect(at("x not in (|")).toMatchObject({ expect: "value", col: "x", values: [] });
    expect(at('x not contains "a" |')).toMatchObject({ expect: "and" });
  });

  it("is a problem as the clause would be, in a not", () => {
    const filters = [
      new ColumnFilter({ column: "x", type: "range", values: [5] }, 1, []),
      new ColumnFilter({ column: "y", type: "facet", values: ["a", "b"] }, 2, []),
      new ColumnFilter({ column: "z", type: "text", values: null }, 3, []),
    ];
    const problem = (text: string) => queryProblem(filters, parseQuery(text));
    expect(problem('y not in ("a", null) and z not contains "q" and z not matches /r/ and y in ("b")')).toBeNull();
    expect(problem("x not in (5)")).toEqual({ clause: 0, message: "x has a range filter: use >=, <=, >, <, top or bottom" });
    expect(problem('y not in ("c")')).toEqual({ clause: 0, message: '"c" isn\'t a value of y' });
    expect(problem('z not contains " "')).toEqual({ clause: 0, message: 'z needs text to look for, in an "or" or a "not"' });
  });
});

describe("> and <", () => {
  it("reads them as the strict bounds gt and lt", () => {
    expect(parseQuery('x > 1 and x < 1e1 and d > "2015-06-05" and t<"2015-06-05T09:30"')).toEqual({
      and: [
        { col: "x", op: "gt", value: 1 },
        { col: "x", op: "lt", value: 10 },
        { col: "d", op: "gt", value: "2015-06-05" },
        { col: "t", op: "lt", value: "2015-06-05T09:30" },
      ],
    });
    // (`>=` is one symbol)
    expect(parseQuery("x>=1 and x<2")).toEqual({
      and: [
        { col: "x", op: "gte", value: 1 },
        { col: "x", op: "lt", value: 2 },
      ],
    });
    // (Before `>` and `<`, `not` is a column's name)
    expect(parseQuery("not > 1 or not not < 2")).toEqual({
      and: [{ or: [{ col: "not", op: "gt", value: 1 }, { not: { col: "not", op: "lt", value: 2 } }] }],
    });
  });

  it("says what's wrong, and where", () => {
    const bound = "expected a number, or a date in double quotes";
    expect(error("a >")).toBe(`${bound}, at the end`);
    expect(error("a > x")).toBe(`${bound}, at character 5`);
    expect(error("a > = 1")).toBe(`${bound}, at character 5`);
    expect(error("a <> 1")).toBe(`${bound}, at character 4`);
    expect(error("a < 1 < 2")).toBe('expected "and", "or" or the end of the query, at character 7');
    expect(error("> 1")).toBe("expected a column name, at character 1");
    expect(error("x not > 1")).toBe('expected "contains", "matches" or "in", at character 7');
  });

  it("writes them as > and <, which parseQuery reads back", () => {
    const query: FilterQuery = {
      and: [
        { col: "x", op: "gt", value: 1.5 },
        { not: { col: "d", op: "lt", value: "2015-06-05" } },
        { or: [{ col: "x", op: "lt", value: -0.25 }, { not: { col: "not", op: "gt", value: 2 } }] },
      ],
    };
    expect(formatQuery(query)).toBe('x > 1.5 and not d < "2015-06-05" and (x < -0.25 or not not > 2)');
    expect(parseQuery(formatQuery(query))).toEqual(query);
  });

  it("says what each part is, where the clauses are, and what goes at the caret", () => {
    const roles = (text: string) => readQuery(text).parts.map((part) => [part.text, part.role]);
    expect(roles('x > 1 and not > "2015-06-05"')).toEqual([
      ["x", "column"],
      [">", "keyword"],
      ["1", "number"],
      ["and", "keyword"],
      ["not", "column"],
      [">", "keyword"],
      ['"2015-06-05"', "string"],
    ]);
    expect(roles("x not > 1").map(([, role]) => role)).toEqual(["column", "keyword", null, null]);
    const text = "x > 1 or y < 2";
    expect(readQuery(text).clauses.map(([from, to]) => text.slice(from, to))).toEqual(["x > 1", "y < 2"]);
    const at = (typed: string) => queryContext(typed.replace("|", ""), typed.indexOf("|"));
    expect(at("x <|")).toMatchObject({ expect: "op", col: "x", prefix: "<" });
    expect(at("x > |")).toMatchObject({ expect: "bound", col: "x" });
    expect(at('d < "2015|"')).toMatchObject({ expect: "bound", col: "d", prefix: '"2015', from: 4, to: 10 });
    expect(at("x < 1 |")).toMatchObject({ expect: "and" });
  });

  it("is a problem as >= and <= are, and once each in an and", () => {
    const filters = [
      new ColumnFilter({ column: "x", type: "range", values: [5] }, 1, []),
      new ColumnFilter({ column: "y", type: "text", values: null }, 2, []),
      new ColumnFilter({ column: "d", type: "date", values: ["2015-06-15"] }, 3, [], null, "date"),
    ];
    const problem = (text: string) => queryProblem(filters, parseQuery(text));
    expect(problem('x >= 1 and x > 1 and x < 9 and d > "2015-01-01" and not d < "2015-02-01"')).toBeNull();
    expect(problem("x > 1 or x > 2")).toBeNull();
    expect(problem("x > 1 and x > 2")).toEqual({ clause: 1, message: "x has more than one > clause" });
    expect(problem("x < 1 and (x <= 2 and x < 3)")).toEqual({ clause: 2, message: "x has more than one < clause" });
    expect(problem('x > "5"')).toEqual({ clause: 0, message: "x has a range filter: give a number" });
    expect(problem("y < 1")).toEqual({ clause: 0, message: "y has a text filter: use contains or matches" });
    expect(problem("d > 2015")).toEqual({ clause: 0, message: 'd has a date filter: give a date in double quotes ("YYYY-MM-DD")' });
    expect(problem('d < "2015-06-15T09:30"')).toEqual({
      clause: 0,
      message: '"2015-06-15T09:30" isn\'t a date ("YYYY-MM-DD"), and d has dates without times',
    });
  });
});

describe("top and bottom", () => {
  it("reads them as the clauses top_n and bottom_n, of a whole number", () => {
    expect(parseQuery("x top 10 and d BOTTOM 3 and `a b` Top 1")).toEqual({
      and: [
        { col: "x", op: "top_n", value: 10 },
        { col: "d", op: "bottom_n", value: 3 },
        { col: "a b", op: "top_n", value: 1 },
      ],
    });
    // (Before `top` and `bottom`, `not` is a column's name; and so are they, where a column goes)
    expect(parseQuery("not top 1 or not not bottom 2")).toEqual({
      and: [{ or: [{ col: "not", op: "top_n", value: 1 }, { not: { col: "not", op: "bottom_n", value: 2 } }] }],
    });
    expect(parseQuery("top top 2")).toEqual({ and: [{ col: "top", op: "top_n", value: 2 }] });
  });

  it("says what's wrong, and where", () => {
    const count = "expected a whole number (at least 1)";
    expect(error("x top")).toBe(`${count}, at the end`);
    expect(error("x top 0")).toBe(`${count}, at character 7`);
    expect(error("x top 1.5")).toBe(`${count}, at character 7`);
    expect(error("x top -1")).toBe(`${count}, at character 7`);
    expect(error("x top 1e3")).toBe(`${count}, at character 7`);
    expect(error("x bottom x")).toBe(`${count}, at character 10`);
    expect(error('x top "3"')).toBe(`${count}, at character 7`);
    expect(error("x top 9007199254740992")).toBe("the number 9007199254740992 is too large, at character 7");
    expect(error("x top 3 4")).toBe('expected "and", "or" or the end of the query, at character 9');
    expect(error("x not top 3")).toBe('expected "contains", "matches" or "in", at character 7');
  });

  it("writes them as top and bottom, which parseQuery reads back", () => {
    const query: FilterQuery = {
      and: [
        { col: "x", op: "top_n", value: 10 },
        { not: { col: "d", op: "bottom_n", value: 1 } },
        { or: [{ col: "top", op: "top_n", value: 2 }, { col: "Bottom", op: "bottom_n", value: 3 }] },
      ],
    };
    // (A column named `top` or `bottom` in backticks, as they're ops after `not`)
    expect(formatQuery(query)).toBe("x top 10 and not d bottom 1 and (`top` top 2 or `Bottom` bottom 3)");
    expect(parseQuery(formatQuery(query))).toEqual(query);
    expect(formatQuery({ and: [{ not: { col: "not", op: "top_n", value: 1 } }] })).toBe("not not top 1");
  });

  it("says what each part is, where the clauses are, and what goes at the caret", () => {
    const roles = (text: string) => readQuery(text).parts.map((part) => [part.text, part.role]);
    expect(roles("x top 3 and top BOTTOM 1")).toEqual([
      ["x", "column"],
      ["top", "keyword"],
      ["3", "number"],
      ["and", "keyword"],
      ["top", "column"],
      ["BOTTOM", "keyword"],
      ["1", "number"],
    ]);
    expect(roles("x top 0").map(([, role]) => role)).toEqual(["column", "keyword", null]);
    expect(roles("x top 1.5").map(([, role]) => role)).toEqual(["column", "keyword", null]);
    const text = "x top 3 or y bottom 2";
    expect(readQuery(text).clauses.map(([from, to]) => text.slice(from, to))).toEqual(["x top 3", "y bottom 2"]);
    const at = (typed: string) => queryContext(typed.replace("|", ""), typed.indexOf("|"));
    expect(at("x to|")).toMatchObject({ expect: "op", col: "x", prefix: "to" });
    expect(at("x top |")).toMatchObject({ expect: "count", col: "x" });
    expect(at("x BOTTOM |")).toMatchObject({ expect: "count", col: "x" });
    expect(at("x top 3 |")).toMatchObject({ expect: "and" });
  });

  it("is a problem on a filter that isn't a range or a date's, and once each in an and", () => {
    const filters = [
      new ColumnFilter({ column: "x", type: "range", values: [5] }, 1, []),
      new ColumnFilter({ column: "y", type: "text", values: null }, 2, []),
      new ColumnFilter({ column: "d", type: "date", values: ["2015-06-15"] }, 3, [], null, "date"),
      new ColumnFilter({ column: "f", type: "facet", values: ["a"] }, 4, []),
    ];
    const problem = (text: string) => queryProblem(filters, parseQuery(text));
    expect(problem("x top 1 and x bottom 2 and x > 1 and d top 3 and not d bottom 1")).toBeNull();
    expect(problem("x top 1 or x top 2")).toBeNull();
    expect(problem("x top 1 and x top 2")).toEqual({ clause: 1, message: "x has more than one top clause" });
    expect(problem("y top 1")).toEqual({ clause: 0, message: "y has a text filter: use contains or matches" });
    expect(problem("f bottom 1")).toEqual({ clause: 0, message: "f has a facet filter: use in" });
    expect(problem("q top 1")).toEqual({ clause: 0, message: "q isn't a column with a filter" });
  });
});
