/**
 * The GTI spec: what `<gt-table>` knows about a table beyond its static HTML.
 *
 * Producers (Great Tables' `great_tables/_gti/_spec.py`, later R gt) embed it as JSON in a
 * `<script type="application/json" data-gti-spec>` inside the element. These types mirror the
 * Python `TypedDict`s; fields may be added without a version change, so unknown ones are ignored.
 */

import { dateKey } from "./filter";

export const SPEC_VERSION = 1;

export type ColumnKind =
  | "number"
  | "string"
  | "boolean"
  | "date"
  | "datetime"
  | "time"
  | "duration"
  | "category"
  | "other";

export interface ColumnSpec {
  /** The column's name in the data; `null` for the stub column holding summary row labels. */
  id: string | null;
  role: "stub" | "data";
  kind: ColumnKind;
  align: string | null;
  /** The id of the column's label cell, if it has one. */
  header: string | null;
  /**
   * Whether readers can sort by the column, search it, and resize it, where the table lets them
   * (`controls`). Without them, they can.
   */
  sortable?: boolean;
  searchable?: boolean;
  resizable?: boolean;
  /**
   * The side a data column is pinned to, in the column order: the stub's (`"start"`, after it), or
   * the other (`"end"`). Pinned columns are next to their side. Without it, it isn't pinned.
   */
  pin?: "start" | "end" | null;
  /** Whether readers can hide a data column. Without it, they can't. */
  hideable?: boolean;
  /**
   * Whether readers can move a data column: among the reorderable columns next to it, under the
   * same spanners and pinned to the same side. Without it, they can't.
   */
  reorderable?: boolean;
  /**
   * Whether readers can group the rows by a data column (one with ranks, in a table without row
   * groups or summary rows). Without it, they can't.
   */
  groupable?: boolean;
  /**
   * A data column's priority, for a table that drops columns to fit its container: those without
   * one drop first (from the last), then those with the highest (from the last, among equals);
   * those with 1 never do. Without it, it has none.
   */
  priority?: number | null;
  /** The short name of the column's dtype (as Polars prints it: `"f64"`), shown under its label. Without it, none. */
  dtype?: string | null;
  /** The data rows whose value is missing, whose cells are tinted. Without it, none are. */
  missing?: number[] | null;
}

/**
 * A column left out of the table but kept for querying: filtered (from the query bar) and sorted by
 * (from code, or the URL), but not searched or exported.
 */
export interface QueryColumnSpec {
  id: string;
  kind: ColumnKind;
  /** The text of its label. */
  label: string;
  /**
   * Each data row's text, for a filter on the text it would show (what it's matched against: that
   * text, then after a newline what it wouldn't show), or a facet (its value's label); or `null`.
   */
  texts: string[] | null;
}

export interface SpannerSpec {
  id: string;
  level: number;
  columns: string[];
  header: string | null;
}

export interface StubSpec {
  columns: string[];
  groups_as_column: boolean;
}

export interface GroupSpec {
  id: string | null;
  /** The group's data rows, in display order. */
  rows: number[];
}

export interface GroupHeadingRow {
  group: string | null;
}

export interface SummaryRow {
  summary: string;
  group: string | null;
  side: "top" | "bottom";
}

export interface GrandSummaryRow {
  grand_summary: string;
  side: "top" | "bottom";
}

export interface StripingSpec {
  /** Whether alternate data rows have striped stub cells. */
  stub: boolean;
  /** Whether alternate data rows have striped body cells. */
  body: boolean;
}

export type SelectionMode = "single" | "multiple";

const SELECTION_MODES: readonly unknown[] = ["single", "multiple", null];

export interface ControlsSpec {
  /** Whether column labels have a button that sorts by their column (and sort on a click). */
  sorting: boolean;
  /** Whether there's a search box. */
  search: boolean;
  /** Whether column labels have handles for resizing their columns. */
  resizing: boolean;
  /** Whether data rows can be selected: one at a time, several, or not at all. */
  selection: SelectionMode | null;
  /**
   * Whether the search and page controls are in one bar below the table (GTI's), rather than a
   * search box above the table and page controls below it (as `pagination.type` says). Without
   * it, the latter.
   */
  bar?: boolean;
}

/** How page controls look: page numbers, previous/next only, first/previous/next/last, or a page input. */
export type PaginationType = "numbers" | "simple" | "full" | "jump";

export interface PaginationSpec {
  /** Whether rows are split into pages. */
  enabled: boolean;
  /** The number of data rows on a page, to start with. */
  page_size: number;
  /** The page sizes the reader can choose from (with `size_select`). */
  page_sizes: number[];
  /** Whether the reader can choose the page size. */
  size_select: boolean;
  /** Whether to say which rows are shown ("11–20 of 310 rows"). */
  info: boolean;
  type: PaginationType;
}

export interface DisplaySpec {
  /** Whether data rows are highlighted under the pointer, or when tapped on a touch screen. */
  highlight: boolean;
  /** Whether rows are compact (already in the table's CSS, as the producer made it). */
  compact: boolean;
  /**
   * Whether cell text wraps; if not, text cut off by a column's width ends in an ellipsis. A number
   * of lines: it wraps to at most that many, every data row that tall, its text cut at the last;
   * `"auto"`: as many as the data needs (see `chooseLines()`), in a table with pages.
   */
  wrap: boolean | number | "auto";
  /** Whether the column labels and cells are in a monospaced font. Without it, not. */
  monospace?: boolean;
  /**
   * Whether the parts GTI adds (its status line, column controls, bar, and so on) are named over
   * the table from the start, for good, as on a docs page (rather than on `?`). Without it, not.
   */
  parts?: boolean;
  /** Whether each data row has its number (its place in the data, from `row_start`) before its cells. Without it, not. */
  row_numbers?: boolean;
  /** The first row's number: 0 (as a DataFrame's index has it) or 1 (as a database's). Without it, 1. */
  row_start?: 0 | 1;
  /** Whether the number of rows and columns (and of those shown) is above the table. Without it, not. */
  dimensions?: boolean;
  /** What the data is, which the dimensions start with ("Polars DataFrame"); `null` (or without it) to say nothing of it. */
  data_kind?: string | null;
}

export interface LayoutSpec {
  /**
   * The most the table can take up (a CSS length) before its body scrolls, under column labels
   * that stay in view; `null` to grow with its content.
   */
  height: string | null;
  /**
   * What the table does when it's wider than its container: `"scroll"` sideways, with the stub
   * pinned (and the title and notes kept in view); `null` to scroll sideways as GT's table does;
   * or drop columns until it fits (`"collapse"`, or `"auto"` with priorities), then scroll.
   */
  responsive: ResponsiveMode | null;
  /**
   * The container width (in px) below which a `"stack"` table is stacked, its rows
   * becoming cards (by the table's own CSS, which has the same width); 420 if left out.
   */
  stack_below?: number;
}

/**
 * How the table fits its container: by scrolling sideways (`"scroll"`), or, in a narrow one, as
 * cards (`"stack"`), by dropping columns by their priority (`"collapse"`, each row showing those
 * dropped from it on demand), or (`"auto"`) as `"collapse"` if any column has a priority, else as
 * `"scroll"` (a table is only stacked when it's asked to be).
 */
export type ResponsiveMode = "scroll" | "stack" | "collapse" | "auto";

/**
 * How a column is filtered: by the text it shows, a choice of its values, a range of its numbers, a
 * range of its dates (or dates and times), or one of its booleans (or a missing value).
 */
export type FilterType = "text" | "facet" | "range" | "date" | "bool";

const FILTER_TYPES: readonly unknown[] = ["text", "facet", "range", "date", "bool"];

/** A data value, as JSON holds it (dates and times as ISO 8601 text). */
export type FilterValue = string | number | boolean | null;

export interface FilterSpec {
  column: string;
  type: FilterType;
  /**
   * A facet, range, date or bool filter column's distinct values, in the order of its ranks (a data
   * row's value is `values[rank]`; a date filter's are ISO 8601 text, a bool filter's booleans);
   * `null` for a text filter.
   */
  values: FilterValue[] | null;
  /**
   * The data rows whose value is missing, in order: `null`, or NaN in a column of floats (as an
   * `is_null` clause has them). Without it, the rows whose rank is `null`. A remote table's has
   * its first one only, if there's any (so that a facet has a missing value to choose).
   */
  missing?: number[];
  /**
   * The text a row with each of the values shows (with its whitespace collapsed), in the order of
   * `values`, for a facet or a bool filter's choices. Without it, the text the table's rows with
   * them show (or the values themselves, without any).
   */
  labels?: string[];
}

/** A column's profile: a histogram of its numbers or dates, or bars for its most common values. */
export type ProfilePlot = "histogram" | "top";

const PROFILE_PLOTS: readonly unknown[] = ["histogram", "top"];

export interface ProfileSpec {
  column: string;
  plot: ProfilePlot;
  /**
   * A histogram's distinct values, in the order of the column's ranks (numbers, or dates and times
   * as ISO 8601 text); `null` for "top". (A spec can leave a histogram's as `null` when its
   * column's filter has the same values, which it takes.)
   */
  values: FilterValue[] | null;
}

/** A column to sort by, as a spec's view has it. */
export interface ViewSortSpec {
  column: string;
  descending: boolean;
}

/**
 * How the table is shown to start with: its filter (a query, as the `filter` property takes), its
 * sort keys, the hideable columns hidden (in column order; without them, none), and the groupable
 * column the rows are grouped by (without it, or with `null`, none). Applied as the table is made
 * ready, without events.
 */
export interface ViewSpec {
  filter: { and: unknown[] } | null;
  sort: ViewSortSpec[];
  hidden?: string[];
  group_by?: string | null;
}

/**
 * How readers can export the rows: by copying them, or downloading them as CSV, TSV or JSON; or
 * copy the code that filters and sorts the data as the view does.
 */
export type ExportFormat = "clipboard" | "csv" | "tsv" | "json" | "code";

const EXPORT_FORMATS: readonly unknown[] = ["clipboard", "csv", "tsv", "json", "code"];

/** The library code is for. */
export type CodeBackend = "polars" | "pandas" | "narwhals";

export const CODE_BACKENDS: readonly unknown[] = ["polars", "pandas", "narwhals"];

/** What the code goes by, of a column the view can filter or sort by. */
export interface CodeColumnSpec {
  /** Its type: of strings, of floats, of integers, of categories, of dates, of dates and times, or another. */
  dtype: "string" | "float" | "integer" | "categorical" | "date" | "datetime" | "other";
  /** Whether it's of a pandas nullable dtype (whose comparisons can be missing). */
  nullable: boolean;
  /** A facet's values (as its filter's `values` are), as Python; `null` for one that can't be. */
  literals: (string | null)[] | null;
}

/** What the code for the view needs: the library to write it for first (the data's), and the columns. */
export interface CodeSpec {
  backend: CodeBackend;
  columns: Record<string, CodeColumnSpec>;
}

/**
 * The export button in the control bar: what it offers, the name of a download (without its
 * extension), and (with "code") what the view's code needs.
 */
export interface ExportSpec {
  formats: ExportFormat[];
  filename: string;
  code?: CodeSpec | null;
}

/**
 * Where the reader's view (filters, sort, search, page, page size, hidden columns and grouping) is kept, so
 * that it's there when the page is opened again: in the page's URL, as parameters named after
 * `key` (the table's ID), and in the browser's storage; and whether the reader's changes to it can
 * be undone.
 */
export interface ViewStateSpec {
  url: boolean;
  storage: boolean;
  key: string | null;
  undo: boolean;
}

/**
 * The tables on the page this one is linked to (those with the same `group`), and the column whose
 * values (`keys`, one per data row; `null` where it's missing) link their rows: the rows selected
 * in one filter the others to those with the same values. The table's `name` (its title, or ID)
 * and the text of the column's `label` are what the others say they're filtered by.
 */
export interface LinkSpec {
  group: string;
  on: string;
  name: string | null;
  label: string;
  keys: FilterValue[];
}

/**
 * A column whose `data_color()` fill is made again from the rows the search and filters keep: its
 * data rows colored (`rows`, with a value) and their `values` (numbers, `"Infinity"` or
 * `"-Infinity"`; or for text, indexes of its `levels`, in the order they first come). The fill is
 * the `palette`'s color (mixed in CIELAB) at the value's place in the range of those of the rows
 * kept (made even around the `midpoint`, if there is one), or at its level's among theirs (with
 * `in_order`, the palette's colors in order, when there are no more levels than colors), with
 * `alpha` (hex) after it; and the text is black or white, by `text`'s contrast (unless it's
 * `null`). The `fixed` rows keep their colors, but count for the range.
 */
export interface ColorSpec {
  column: string;
  rows: number[];
  values: (number | string)[];
  levels: string[] | null;
  palette: string[];
  alpha: string;
  midpoint: number | null;
  text: "apca" | "wcag" | null;
  fixed: number[];
  // (Left out by producers that spread the levels along the palette)
  in_order?: boolean;
}

/**
 * What a remote table's body has to start with: the rows of the first page of the view (`rows`,
 * in order), of the `count` rows it keeps. Its other rows come from its source's `page()`.
 */
export interface RemoteSpec {
  count: number;
  rows: number[];
}

/** One `<tr>` of the table body: a data row's index, or a structural row. */
export type BodyRow = number | GroupHeadingRow | SummaryRow | GrandSummaryRow;

export interface Spec {
  version: number;
  /** The number of data rows; data rows are numbered 0 to `nrows - 1`, by position in the data. */
  nrows: number;
  columns: ColumnSpec[];
  /** The columns only for querying, in column order. Without it, none. */
  query_columns?: QueryColumnSpec[];
  spanners: SpannerSpec[];
  stub: StubSpec;
  groups: GroupSpec[];
  body: BodyRow[];
  /**
   * Per sortable column, each data row's dense sort rank (`null` for a missing value); a remote
   * table's are empty (its source sorts the rows).
   */
  ranks: Record<string, (number | null)[]>;
  striping: StripingSpec;
  controls: ControlsSpec;
  pagination: PaginationSpec;
  display: DisplaySpec;
  layout: LayoutSpec;
  /** The columns readers can filter by, in column order. Without it, none. */
  filters?: FilterSpec[];
  /** The columns with a profile under their label, in column order. Without it, none. */
  profiles?: ProfileSpec[];
  /** How the table is shown to start with. Without it, unfiltered and in its rows' order. */
  view?: ViewSpec;
  /** How readers can export the rows (from GTI's control bar). Without it (or any formats), they can't. */
  export?: ExportSpec;
  /** Where the reader's view is kept, and whether it can be undone. Without it, it isn't, and can't be. */
  view_state?: ViewStateSpec;
  /**
   * The data rows with details, which readers can show under them: each row's are the contents of
   * a `<template data-gti-details="row">` in the element. Without it, none.
   */
  details?: number[];
  /** The tables this one is linked to. Without it (or with `null`), none. */
  link?: LinkSpec | null;
  /** The columns whose `data_color()` colors are made again from the rows kept. Without it, none. */
  colors?: ColorSpec[];
  /**
   * For a table whose body has only some of its data rows (a page of them), what it has to start
   * with; its source (see `DataSource.page()`) has the others, and does the sorting and querying.
   * Without it, the body has every row.
   */
  remote?: RemoteSpec;
}

export class SpecError extends Error {
  override name = "SpecError";
}

const isObject = (x: unknown): x is Record<string, unknown> =>
  typeof x === "object" && x !== null && !Array.isArray(x);

const isPageSize = (x: unknown): x is number => Number.isInteger(x) && (x as number) > 0;

const PAGINATION_TYPES: readonly unknown[] = ["numbers", "simple", "full", "jump"];

const isIndex = (x: unknown, n: number): x is number =>
  Number.isInteger(x) && (x as number) >= 0 && (x as number) < n;

const isFilterValue = (x: unknown): x is FilterValue =>
  x === null || typeof x === "string" || typeof x === "boolean" || (typeof x === "number" && Number.isFinite(x));

function isBodyRow(x: unknown, nrows: number): x is BodyRow {
  if (typeof x === "number") {
    return isIndex(x, nrows);
  }
  return isObject(x) && ("group" in x || "summary" in x || "grand_summary" in x);
}

/**
 * Parse and check a spec. Checks the structure the element relies on, not every field.
 *
 * @throws {SpecError} if the text isn't a spec this version of the runtime can use.
 */
export function parseSpec(text: string): Spec {
  let raw: unknown;
  try {
    raw = JSON.parse(text);
  } catch (err) {
    throw new SpecError(`the spec isn't valid JSON (${(err as Error).message})`);
  }

  if (!isObject(raw) || !Number.isInteger(raw.version)) {
    throw new SpecError("the spec has no version");
  }
  if (raw.version !== SPEC_VERSION) {
    throw new SpecError(`spec version ${raw.version} isn't supported (expected ${SPEC_VERSION})`);
  }

  const nrows = raw.nrows;
  if (!Number.isInteger(nrows) || (nrows as number) < 0) {
    throw new SpecError("`nrows` must be a non-negative integer");
  }
  for (const key of ["columns", "spanners", "groups", "body"]) {
    if (!Array.isArray(raw[key])) {
      throw new SpecError(`\`${key}\` must be an array`);
    }
  }
  const column = (raw.columns as unknown[]).findIndex(
    (column) =>
      !isObject(column) ||
      !["sortable", "searchable", "resizable", "hideable", "reorderable", "groupable"].every((key) => column[key] === undefined || typeof column[key] === "boolean") ||
      ![undefined, null, "start", "end"].includes(column.pin as string) ||
      !(column.priority == null || (Number.isInteger(column.priority) && (column.priority as number) > 0)) ||
      !(column.dtype == null || typeof column.dtype === "string") ||
      !(column.missing == null || (Array.isArray(column.missing) && column.missing.every((row) => isIndex(row, nrows as number)))),
  );
  if (column >= 0) {
    throw new SpecError(
      `\`columns[${column}]\` must be an object, saying whether it's sortable, searchable, resizable, hideable, reorderable and groupable with \`true\` or \`false\`, the side it's pinned to (\`"start"\` or \`"end"\`), if it is, its priority (a positive integer), its dtype (text) and its rows with missing values (data rows' indexes), if it has them`,
    );
  }
  const queries = raw.query_columns;
  if (
    queries !== undefined &&
    !(
      Array.isArray(queries) &&
      queries.every(
        (query) =>
          isObject(query) &&
          typeof query.id === "string" &&
          !(raw.columns as unknown[]).some((column) => (column as Record<string, unknown>).id === query.id) &&
          typeof query.label === "string" &&
          (query.texts === null || (Array.isArray(query.texts) && query.texts.length === nrows && query.texts.every((text) => typeof text === "string"))),
      )
    )
  ) {
    throw new SpecError("`query_columns` must be columns with an `id` (not one of `columns`), a `label`, and `texts` for every data row (or `null`), if given");
  }
  if (!isObject(raw.stub) || !isObject(raw.ranks)) {
    throw new SpecError("`stub` and `ranks` must be objects");
  }
  const striping = raw.striping;
  if (!isObject(striping) || typeof striping.stub !== "boolean" || typeof striping.body !== "boolean") {
    throw new SpecError("`striping` must say whether the stub and body are striped");
  }
  const controls = raw.controls;
  if (
    !isObject(controls) ||
    typeof controls.sorting !== "boolean" ||
    typeof controls.search !== "boolean" ||
    typeof controls.resizing !== "boolean" ||
    !SELECTION_MODES.includes(controls.selection)
  ) {
    throw new SpecError(
      "`controls` must say whether sorting, search and resizing are on, and how rows are selected",
    );
  }
  if (!(controls.bar === undefined || typeof controls.bar === "boolean")) {
    throw new SpecError("`controls.bar` must be `true` or `false`, if given");
  }
  const pagination = raw.pagination;
  if (
    !isObject(pagination) ||
    typeof pagination.enabled !== "boolean" ||
    typeof pagination.size_select !== "boolean" ||
    typeof pagination.info !== "boolean" ||
    !isPageSize(pagination.page_size) ||
    !Array.isArray(pagination.page_sizes) ||
    !pagination.page_sizes.every(isPageSize) ||
    !PAGINATION_TYPES.includes(pagination.type)
  ) {
    throw new SpecError(
      "`pagination` must have a positive `page_size` and `page_sizes`, a known `type`, and say " +
        "whether pages, a page size select and page info are on",
    );
  }

  const display = raw.display;
  if (
    !isObject(display) ||
    typeof display.highlight !== "boolean" ||
    typeof display.compact !== "boolean" ||
    !(typeof display.wrap === "boolean" || display.wrap === "auto" || (Number.isInteger(display.wrap) && (display.wrap as number) > 0)) ||
    !["monospace", "parts", "row_numbers", "dimensions"].every((key) => display[key] === undefined || typeof display[key] === "boolean") ||
    !(display.data_kind === undefined || display.data_kind === null || typeof display.data_kind === "string") ||
    !(display.row_start === undefined || display.row_start === 0 || display.row_start === 1)
  ) {
    throw new SpecError(
      "`display` must say whether rows are highlighted and compact, and text wraps (or to how many lines, or `'auto'`) (and whether text is monospaced, the parts named, rows are numbered and from 0 or 1, and the dimensions shown, and what the data is, if given)",
    );
  }
  const layout = raw.layout;
  if (
    !isObject(layout) ||
    !(layout.height === null || (typeof layout.height === "string" && layout.height.trim() !== ""))
  ) {
    throw new SpecError("`layout` must have a `height`: a CSS length, or `null`");
  }
  if (!(layout.responsive === null || ["scroll", "stack", "collapse", "auto"].includes(layout.responsive as string))) {
    throw new SpecError('`layout.responsive` must be "scroll", "stack", "collapse", "auto", or `null`');
  }
  const below = layout.stack_below;
  if (
    below !== undefined &&
    !(typeof below === "number" && Number.isFinite(below) && below > 0)
  ) {
    throw new SpecError("`layout.stack_below` must be a positive number of pixels");
  }

  const body = raw.body as unknown[];
  const bad = body.findIndex((row) => !isBodyRow(row, nrows as number));
  if (bad >= 0) {
    throw new SpecError(`\`body[${bad}]\` isn't a data row index or a structural row`);
  }

  const remote = raw.remote;
  if (remote !== undefined) {
    const rows = isObject(remote) ? remote.rows : undefined;
    const inBody = new Set(body);
    if (
      !isObject(remote) ||
      !(Number.isInteger(remote.count) && (remote.count as number) >= 0 && (remote.count as number) <= (nrows as number)) ||
      !Array.isArray(rows) ||
      !rows.every((row) => typeof row === "number" && inBody.has(row)) ||
      new Set(rows).size !== rows.length
    ) {
      throw new SpecError("`remote` must have the `count` of rows the view keeps, and the `rows` of its first page (data rows of the body's), if given");
    }
  }

  for (const [column, ranks] of Object.entries(raw.ranks)) {
    if (!Array.isArray(ranks) || (ranks.length !== nrows && !(remote !== undefined && ranks.length === 0))) {
      throw new SpecError(`\`ranks.${column}\` must have one entry per data row`);
    }
  }

  const filters = raw.filters;
  if (filters !== undefined) {
    if (!Array.isArray(filters)) {
      throw new SpecError("`filters` must be an array, if given");
    }
    const allRanks = raw.ranks as Record<string, unknown>;
    filters.forEach((filter: unknown, i) => {
      const column = isObject(filter) ? filter.column : undefined;
      const ranks =
        typeof column === "string" && Object.prototype.hasOwnProperty.call(allRanks, column)
          ? allRanks[column]
          : undefined;
      const values = isObject(filter) ? filter.values : undefined;
      if (
        !isObject(filter) ||
        typeof column !== "string" ||
        !FILTER_TYPES.includes(filter.type) ||
        (filter.type === "text"
          ? values != null
          : !Array.isArray(values) ||
            !values.every(isFilterValue) ||
            (filter.type === "date" && !values.every((value) => value === null || (typeof value === "string" && dateKey(value) !== null))) ||
            (filter.type === "bool" && !values.every((value) => typeof value === "boolean")) ||
            !Array.isArray(ranks) ||
            !ranks.every((rank) => rank === null || isIndex(rank, values.length)))
      ) {
        throw new SpecError(
          `\`filters[${i}]\` must name a column and a known \`type\`, with \`values\` for every rank of a facet, range, date or bool filter (a date filter's as ISO 8601 text, a bool filter's booleans)`,
        );
      }
      const { missing, labels } = filter;
      if (missing !== undefined && !(Array.isArray(missing) && missing.every((row) => isIndex(row, nrows as number)))) {
        throw new SpecError(`\`filters[${i}].missing\` must be data rows' indexes, if given`);
      }
      if (labels !== undefined && !(Array.isArray(labels) && labels.length === (values as unknown[] | null)?.length && labels.every((label) => typeof label === "string"))) {
        throw new SpecError(`\`filters[${i}].labels\` must be text, one per value, if given`);
      }
    });
  }

  const profiles = raw.profiles;
  if (profiles !== undefined) {
    if (!Array.isArray(profiles)) {
      throw new SpecError("`profiles` must be an array, if given");
    }
    const allRanks = raw.ranks as Record<string, unknown>;
    profiles.forEach((profile: unknown, i) => {
      const column = isObject(profile) ? profile.column : undefined;
      const ranks =
        typeof column === "string" && Object.prototype.hasOwnProperty.call(allRanks, column)
          ? allRanks[column]
          : undefined;
      // (A histogram without values takes its column's filter's)
      if (isObject(profile) && profile.plot === "histogram" && profile.values == null) {
        profile.values = (filters as Record<string, unknown>[] | undefined)?.find((filter) => filter.column === column)?.values;
      }
      const values = isObject(profile) ? profile.values : undefined;
      if (
        !isObject(profile) ||
        typeof column !== "string" ||
        !PROFILE_PLOTS.includes(profile.plot) ||
        !Array.isArray(ranks) ||
        (profile.plot === "top"
          ? values != null
          : !Array.isArray(values) ||
            !values.every((value) => value === null || typeof value === "number" || typeof value === "string") ||
            !ranks.every((rank) => rank === null || isIndex(rank, values.length)))
      ) {
        throw new SpecError(
          `\`profiles[${i}]\` must name a column with ranks and a known \`plot\`, with \`values\` for every rank of a histogram (numbers, or ISO 8601 text)`,
        );
      }
    });
  }

  const view = raw.view;
  if (view !== undefined) {
    const filter = isObject(view) ? view.filter : undefined;
    if (
      !isObject(view) ||
      !(filter === null || (isObject(filter) && Array.isArray(filter.and))) ||
      !Array.isArray(view.sort) ||
      !view.sort.every((key) => isObject(key) && typeof key.column === "string" && typeof key.descending === "boolean") ||
      !(view.hidden === undefined || (Array.isArray(view.hidden) && view.hidden.every((id) => typeof id === "string"))) ||
      !(view.group_by == null || typeof view.group_by === "string")
    ) {
      throw new SpecError(
        "`view` must have a `filter` (`{and: [...]}`, or `null`), `sort` keys with a `column` and `descending`, `hidden` column names, and a `group_by` column name (or `null`), if given",
      );
    }
  }

  const exports = raw.export;
  if (
    exports !== undefined &&
    !(
      isObject(exports) &&
      Array.isArray(exports.formats) &&
      exports.formats.every((format) => EXPORT_FORMATS.includes(format)) &&
      typeof exports.filename === "string" &&
      (exports.code == null || (isObject(exports.code) && CODE_BACKENDS.includes(exports.code.backend) && isObject(exports.code.columns)))
    )
  ) {
    throw new SpecError("`export` must have known `formats`, a `filename`, and a `code` with a known `backend`, if given");
  }

  const state = raw.view_state;
  if (
    state !== undefined &&
    !(
      isObject(state) &&
      typeof state.url === "boolean" &&
      typeof state.storage === "boolean" &&
      (state.key === null || typeof state.key === "string") &&
      ((!state.url && !state.storage) || (typeof state.key === "string" && state.key !== "")) &&
      typeof state.undo === "boolean"
    )
  ) {
    throw new SpecError(
      "`view_state` must say whether the view is kept in the URL and in storage (with a `key` for either), and whether it can be undone, if given",
    );
  }

  const details = raw.details;
  if (details !== undefined && !(Array.isArray(details) && details.every((row) => isIndex(row, nrows as number)))) {
    throw new SpecError("`details` must be data rows' indexes, if given");
  }

  const link = raw.link;
  if (
    link != null &&
    !(
      isObject(link) &&
      typeof link.group === "string" &&
      link.group !== "" &&
      typeof link.on === "string" &&
      (link.name === null || typeof link.name === "string") &&
      typeof link.label === "string" &&
      Array.isArray(link.keys) &&
      link.keys.length === nrows &&
      link.keys.every(isFilterValue)
    )
  ) {
    throw new SpecError("`link` must have a `group`, an `on` column with its `label`, a `name`, and a key per data row, if given");
  }

  const colors = raw.colors;
  if (colors !== undefined) {
    if (!Array.isArray(colors)) {
      throw new SpecError("`colors` must be a list, if given");
    }
    colors.forEach((color: unknown, i) => {
      const levels = isObject(color) ? color.levels : undefined;
      const rows = isObject(color) ? color.rows : undefined;
      if (
        !isObject(color) ||
        !(raw.columns as Record<string, unknown>[]).some((column) => column.id === color.column && column.role === "data") ||
        !Array.isArray(rows) ||
        !rows.every((row) => isIndex(row, nrows as number)) ||
        !Array.isArray(color.values) ||
        color.values.length !== rows.length ||
        !(levels === null || (Array.isArray(levels) && levels.every((level) => typeof level === "string"))) ||
        !color.values.every((value) =>
          levels === null
            ? (typeof value === "number" && Number.isFinite(value)) || value === "Infinity" || value === "-Infinity"
            : isIndex(value, levels.length),
        ) ||
        !Array.isArray(color.palette) ||
        color.palette.length < 2 ||
        !color.palette.every((hex) => typeof hex === "string" && /^#[0-9a-f]{6}$/i.test(hex)) ||
        typeof color.alpha !== "string" ||
        !/^([0-9a-f]{2})?$/i.test(color.alpha) ||
        !(color.midpoint === null || (typeof color.midpoint === "number" && Number.isFinite(color.midpoint))) ||
        !(color.text === null || color.text === "apca" || color.text === "wcag") ||
        !Array.isArray(color.fixed) ||
        !color.fixed.every((row) => isIndex(row, nrows as number)) ||
        !(color.in_order === undefined || typeof color.in_order === "boolean")
      ) {
        throw new SpecError(
          `\`colors[${i}]\` must name a data column, with its \`rows\` and their \`values\` (numbers, or indexes of its \`levels\`), a \`palette\` of two or more #RRGGBB colors, an \`alpha\`, a \`midpoint\`, a \`text\` contrast, the rows \`fixed\`, and \`in_order\` (true or false), if given`,
        );
      }
    });
  }

  return raw as unknown as Spec;
}
