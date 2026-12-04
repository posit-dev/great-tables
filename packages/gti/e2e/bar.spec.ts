import { expect, type Locator, type Page, test } from "@playwright/test";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { CHROMIUM_TOUCH, dataRows, open, ready, tab, visible } from "./helpers";

// GTI tables, with the control bar below them: exibble three times over (24 rows, in two groups),
// 2 rows to a page (12 pages), with a search; as narrow as one column; in a container 300px wide;
// and on one page, with room to scroll past it; and 10 rows to a page, in a body that scrolls.

const RUNTIME = join(dirname(fileURLToPath(import.meta.url)), "..", "..", "..", "great_tables", "js", "gti.js");

const el = (page: Page) => page.locator("gt-table");
const bar = (page: Page) => el(page).locator(".gt-i-bar");
const barButton = (page: Page, name: string) => bar(page).getByRole("button", { name, exact: true });
const field = (page: Page) => bar(page).locator(".gt-i-search-field");
const search = (page: Page) => bar(page).locator("input.gt-i-search");
const pages = (page: Page) => bar(page).locator(".gt-i-bar-pages");
const readout = (page: Page) => bar(page).locator("button.gt-i-readout");
const pageOf = (page: Page) => el(page).evaluate((node) => (node as any).page as number);
const box = (locator: Locator) =>
  locator.evaluate((node) => {
    const { left, right, top, bottom, width } = node.getBoundingClientRect();
    return { left, right, top, bottom, width };
  });

test("is one bar below the table, with no toolbar or pager", async ({ page }) => {
  const errors = await ready(page, "bar.html");
  await expect(bar(page)).toBeVisible();
  await expect(el(page).locator(".gt-i-toolbar, .gt-i-pager")).toHaveCount(0);
  expect((await box(bar(page))).top).toBeGreaterThanOrEqual((await box(el(page).locator("table"))).bottom);
  // In one row, with the page controls at the end, then the info button
  const toggle = await box(barButton(page, "Search the table"));
  const next = await box(barButton(page, "Next page"));
  const info = await box(barButton(page, "Table info"));
  expect(Math.abs(toggle.top - next.top)).toBeLessThan(1);
  expect(Math.abs(info.top - next.top)).toBeLessThan(1);
  expect(info.left).toBeGreaterThanOrEqual(next.right);
  // (Inside the bar's end by as much as its focus ring reaches out of it)
  expect(info.right).toBeCloseTo((await box(bar(page))).right - 3, 0);
  await expect(readout(page)).toHaveText("1/12");
  await expect(readout(page)).toHaveAccessibleName("Page 1 of 12");
  expect(errors).toEqual([]);
});

test("is as wide as the table once it's ready, though set up with its first page alone", async ({ page }) => {
  // (As the element says it's ready, before the layout's observed: a bar widened a frame later
  // moves what's beside it, as the parts' names)
  await page.addInitScript(() => {
    new MutationObserver(() => {
      const el = document.querySelector("gt-table");
      if (el?.getAttribute("data-gti-state") === "ready" && (window as any).widths === undefined) {
        const width = (selector: string) => (el.querySelector(selector) as Element).getBoundingClientRect().width;
        (window as any).widths = { bar: width(".gt-i-bar"), table: width("table") };
      }
    }).observe(document, { subtree: true, attributes: true, attributeFilter: ["data-gti-state"] });
  });
  const errors = await ready(page, "bar.html");
  const widths = await page.evaluate(() => (window as any).widths as { bar: number; table: number });
  const all = await box(el(page).locator("table"));
  expect(widths.table).toBeCloseTo(all.width, 1);
  expect(widths.bar).toBeCloseTo(all.width, 1);
  expect(errors).toEqual([]);
});

test("searches from a button that opens a field, which Escape clears and then closes", async ({ page }) => {
  const errors = await ready(page, "bar.html");
  await expect(field(page)).toBeHidden();
  await barButton(page, "Search the table").click();
  await expect(field(page)).toBeVisible();
  await expect(search(page)).toBeFocused();
  await expect(barButton(page, "Search the table")).toBeHidden();

  await page.keyboard.type("apricot");
  await expect(bar(page).locator(".gt-i-search-count")).toHaveText("3 rows");
  await expect(readout(page)).toHaveText("1/2");
  expect(dataRows(await visible(page))).toEqual([0, 8]);

  await page.keyboard.press("Escape");
  await expect(search(page)).toHaveValue("");
  await expect(field(page)).toBeVisible();
  await expect(readout(page)).toHaveText("1/12");
  await page.keyboard.press("Escape");
  await expect(field(page)).toBeHidden();
  await expect(barButton(page, "Search the table")).toBeFocused();
  expect(errors).toEqual([]);
});

test("opens the search on `/` from within the table, and closes an empty one on leaving it", async ({ page }) => {
  const errors = await ready(page, "bar.html");
  await el(page).locator("button.gt-i-sort").first().focus();
  await page.keyboard.press("/");
  await expect(search(page)).toBeFocused();
  await expect(search(page)).toHaveValue("");

  await tab(page, true);
  await expect(field(page)).toBeHidden();

  // A search in force stays shown
  await barButton(page, "Search the table").click();
  await page.keyboard.type("fig");
  await page.keyboard.press("Enter");
  await el(page).locator("button.gt-i-sort").first().focus();
  await expect(field(page)).toBeVisible();
  expect(errors).toEqual([]);
});

test("pages with its arrows, and with the keys in the bar", async ({ page }) => {
  const errors = await ready(page, "bar.html");
  await expect(barButton(page, "Previous page")).toHaveAttribute("aria-disabled", "true");
  await barButton(page, "Next page").click();
  expect(await pageOf(page)).toBe(2);
  await expect(readout(page)).toHaveText("2/12");

  await page.keyboard.press("ArrowRight");
  await page.keyboard.press("PageDown");
  expect(await pageOf(page)).toBe(4);
  await page.keyboard.press("ArrowLeft");
  expect(await pageOf(page)).toBe(3);
  await page.keyboard.press("End");
  await expect(readout(page)).toHaveText("12/12");
  await expect(barButton(page, "Next page")).toHaveAttribute("aria-disabled", "true");
  await page.keyboard.press("Home");
  expect(await pageOf(page)).toBe(1);
  expect(errors).toEqual([]);
});

test("pages with the keys from a click in the table", async ({ page }) => {
  const errors = await ready(page, "bar.html");
  await el(page).locator("tbody td.gt_row").nth(1).click();
  await expect(el(page)).toBeFocused();
  await page.keyboard.press("ArrowRight");
  expect(await pageOf(page)).toBe(2);
  await page.keyboard.press("End");
  await expect(readout(page)).toHaveText("12/12");
  await page.keyboard.press("PageUp");
  expect(await pageOf(page)).toBe(11);
  await page.keyboard.press("Home");
  expect(await pageOf(page)).toBe(1);
  // (Not on the page as a whole, which stays where it was)
  expect(await page.evaluate(() => window.scrollY)).toBe(0);
  expect(errors).toEqual([]);
});

test("leaves the keys to a table that scrolls, but not to its bar", async ({ page }) => {
  // Wider than its room: the side arrows scroll it, and Home and End page
  let errors = await ready(page, "filters-container.html");
  await el(page).locator("tbody td.gt_row").nth(1).click();
  await page.keyboard.press("ArrowRight");
  expect(await pageOf(page)).toBe(1);
  await page.keyboard.press("End");
  expect(await pageOf(page)).toBe(5);
  await barButton(page, "Previous page").focus();
  await page.keyboard.press("ArrowLeft");
  expect(await pageOf(page)).toBe(4);
  expect(errors).toEqual([]);

  // With a body that scrolls: Home, End and Page Up and Down scroll it, and the side arrows page
  errors = await ready(page, "bar-scroll-pages.html");
  await el(page).locator("tbody td.gt_row").first().click();
  await page.keyboard.press("End");
  await page.keyboard.press("PageDown");
  expect(await pageOf(page)).toBe(1);
  await page.keyboard.press("ArrowRight");
  expect(await pageOf(page)).toBe(2);
  await barButton(page, "Next page").focus();
  await page.keyboard.press("End");
  expect(await pageOf(page)).toBe(3);
  expect(errors).toEqual([]);
});

test("goes to the first and last pages, from buttons outside its arrows", async ({ page }) => {
  const errors = await ready(page, "bar.html");
  const [first, last] = [barButton(page, "First page"), barButton(page, "Last page")];
  expect((await box(first)).right).toBeLessThanOrEqual((await box(barButton(page, "Previous page"))).left);
  expect((await box(last)).left).toBeGreaterThanOrEqual((await box(barButton(page, "Next page"))).right);
  await expect(first).toHaveAttribute("aria-disabled", "true");
  await last.click();
  await expect(readout(page)).toHaveText("12/12");
  await expect(last).toHaveAttribute("aria-disabled", "true");
  await expect(first).toHaveAttribute("aria-disabled", "false");
  await first.click();
  expect(await pageOf(page)).toBe(1);
  expect(errors).toEqual([]);
});

test("lists its shortcuts from a button after the search's, which the open search covers", async ({ page }) => {
  const errors = await ready(page, "bar.html");
  const keys = barButton(page, "Keyboard shortcuts");
  const at = await box(keys);
  expect(at.left).toBeGreaterThanOrEqual((await box(barButton(page, "Search the table"))).right);
  await keys.click();
  const panel = bar(page).getByRole("group", { name: "Keyboard shortcuts" });
  await expect(panel).toBeVisible();
  await expect(panel.locator(".gt-i-info-keys")).toContainText("First or last page");
  expect((await box(panel)).bottom).toBeLessThanOrEqual((await box(bar(page))).top);

  await barButton(page, "Search the table").click();
  await expect(panel).toBeHidden();
  await expect(keys).toBeHidden();
  expect((await box(field(page))).right).toBeGreaterThanOrEqual(at.right);
  expect(errors).toEqual([]);
});

test("takes its shortcuts after a click in the table", async ({ page }) => {
  const errors = await ready(page, "bar.html");
  await el(page).locator("tbody td.gt_row").first().click();
  expect(await page.evaluate(() => document.activeElement?.tagName)).toBe("GT-TABLE");
  // (Without a ring around it)
  await expect(el(page)).toHaveCSS("outline-style", "none");
  await page.keyboard.press("/");
  await expect(search(page)).toBeFocused();
  expect(errors).toEqual([]);
});

test("shows in its outline that the table has focus, for its keys", async ({ page }) => {
  // (At once, with no transition, for less motion)
  await page.emulateMedia({ reducedMotion: "reduce" });
  const errors = await ready(page, "bar.html");
  const outline = () =>
    bar(page).evaluate((node) => {
      const { borderTopColor, boxShadow } = getComputedStyle(node, "::before");
      return { borderTopColor, boxShadow };
    });
  const off = await outline();
  expect(off.boxShadow).toBe("none");

  await el(page).locator("tbody td.gt_row").nth(1).click();
  await expect(el(page)).toBeFocused();
  const on = await outline();
  expect(on.boxShadow).not.toBe("none");
  expect(on.borderTopColor).not.toBe(off.borderTopColor);
  // (And with focus on a control in it, as the search)
  await page.keyboard.press("/");
  await expect(search(page)).toBeFocused();
  expect(await outline()).toEqual(on);

  await page.evaluate(() => (document.activeElement as HTMLElement).blur());
  expect(await outline()).toEqual(off);
  expect(errors).toEqual([]);
});

test("names its parts on `?`, apart from each other and by their outlines, until Escape", async ({ page }) => {
  const errors = await ready(page, "bar.html");
  const layer = el(page).locator(".gt-i-parts");
  const names = layer.locator(".gt-i-parts-name");
  await el(page).locator("tbody td.gt_row").nth(1).click();
  await page.keyboard.press("?");
  await expect(layer).toBeVisible();
  for (const name of ["Search", "Keyboard shortcuts", "Page controls", "Page counter", "Table info"]) {
    await expect(names.getByText(name, { exact: true })).toHaveCount(1);
  }
  // (With no focus ring of the browser's around the table, for the key pressed after the click)
  expect(await el(page).evaluate((node) => getComputedStyle(node).outlineStyle)).toBe("none");
  // None over another, each in the table's box, and an outline for each
  const labels = await names.evaluateAll((nodes) =>
    nodes.map((node) => {
      const { left, right, top, bottom } = node.getBoundingClientRect();
      return { left, right, top, bottom };
    }),
  );
  for (const [i, a] of labels.entries()) {
    for (const b of labels.slice(i + 1)) {
      expect(a.left < b.right && b.left < a.right && a.top < b.bottom && b.top < a.bottom).toBe(false);
    }
  }
  const outer = await box(el(page));
  expect(Math.min(...labels.map((label) => label.top))).toBeGreaterThanOrEqual(outer.top - 0.5);
  expect(await layer.locator(".gt-i-parts-box").count()).toBeGreaterThanOrEqual(labels.length);
  // (And follows the table as it changes: the search's open field)
  const before = await names.getByText("Search", { exact: true }).evaluate((node) => node.getBoundingClientRect().left);
  await barButton(page, "Search the table").click();
  await expect(search(page)).toBeFocused();
  await expect(layer).toBeVisible();
  await expect
    .poll(() => names.getByText("Search", { exact: true }).evaluate((node) => node.getBoundingClientRect().left))
    .not.toBe(before);

  await page.keyboard.press("Escape");
  await expect(layer).toHaveCount(0);
  // (The search stays open: Escape went to the names first)
  await expect(search(page)).toBeVisible();

  // From the info panel's button, until a press outside the table
  await barButton(page, "Table info").click();
  await el(page).getByRole("button", { name: "Name the table's parts" }).click();
  await expect(layer).toBeVisible();
  await page.mouse.click(2, outer.bottom + 40);
  await expect(layer).toHaveCount(0);
  expect(errors).toEqual([]);
});

test("names its parts for good, with `parts`, within the container that clips it", async ({ page }) => {
  const errors = await ready(page, "parts.html");
  const layer = el(page).locator(".gt-i-parts");
  const names = layer.locator(".gt-i-parts-name");
  await expect(layer).toBeVisible();
  for (const name of ["Column controls", "Search", "Page controls", "Page counter", "Table info"]) {
    await expect(names.getByText(name, { exact: true })).toHaveCount(1);
  }
  const labels = () =>
    names.evaluateAll((nodes) =>
      nodes.map((node) => {
        const { left, right, top, bottom } = node.getBoundingClientRect();
        return { left, right, top, bottom };
      }),
    );
  // (Each in the box of the container that scrolls, which would cut it off; the bar's below it, in
  // the room the table keeps for them there, off the table)
  const outer = await box(page.locator("div[style*='overflow-x']"));
  const bottom = (await box(bar(page))).bottom;
  for (const label of await labels()) {
    expect(label.left).toBeGreaterThanOrEqual(outer.left - 0.5);
    expect(label.right).toBeLessThanOrEqual(outer.right + 0.5);
    expect(label.top).toBeGreaterThanOrEqual(outer.top - 0.5);
    expect(label.bottom).toBeLessThanOrEqual(outer.bottom + 0.5);
  }
  for (const name of ["Search", "Page controls", "Page counter", "Table info"]) {
    const label = await box(names.getByText(name, { exact: true }));
    expect(label.top).toBeGreaterThan(bottom);
  }

  // Not put away by `?`, Escape or a click outside, and the table works under it
  await el(page).locator("tbody td.gt_row").nth(1).click();
  for (const key of ["?", "Escape"]) {
    await page.keyboard.press(key);
  }
  await page.mouse.click(2, outer.bottom + 40);
  await expect(layer).toBeVisible();
  await barButton(page, "Next page").click();
  await expect(readout(page)).toHaveText("2/12");
  // (Nor is there a button or key to name them)
  await barButton(page, "Table info").click();
  await expect(el(page).getByRole("button", { name: "Name the table's parts" })).toHaveCount(0);
  await expect(el(page).locator('[data-gti-key="parts"]')).toHaveCount(0);
  expect(errors).toEqual([]);
});

test("resets the view from a button that shows while there's something to reset", async ({ page }) => {
  const errors = await ready(page, "bar.html");
  const reset = barButton(page, "Reset the view");
  await expect(reset).toBeHidden();
  const before = await visible(page);
  await el(page).locator("button.gt-i-sort").first().click();
  await expect(reset).toBeVisible();
  await expect(reset).toHaveText("Reset");
  // (Just before the info button, in the accent color)
  expect((await box(reset)).right).toBeLessThanOrEqual((await box(barButton(page, "Table info"))).left);
  expect(await reset.evaluate((node) => getComputedStyle(node, "::before").backgroundColor)).toBe("rgb(31, 111, 235)");

  await reset.click();
  await expect(reset).toBeHidden();
  expect(await visible(page)).toEqual(before);
  await expect(barButton(page, "Table info")).toBeFocused();
  expect(errors).toEqual([]);
});

test("names its buttons with tooltips of its own, a moment after the mouse goes onto them", async ({ page }) => {
  const errors = await ready(page, "bar.html");
  const next = barButton(page, "Next page");
  expect(await next.getAttribute("title")).toBeNull();
  const tip = bar(page).getByRole("tooltip");
  await next.hover();
  await expect(tip).toBeVisible();
  await expect(tip).toHaveText("Next page (→)");
  // (Above it, and centered on it)
  const [shown, under] = [await box(tip), await box(next)];
  expect(shown.bottom).toBeLessThanOrEqual(under.top);
  expect((shown.left + shown.right) / 2).toBeCloseTo((under.left + under.right) / 2, 0);

  await page.mouse.move(2, 2);
  await expect(tip).toBeHidden();
  await barButton(page, "Last page").hover();
  await expect(tip).toHaveText("Last page (End)");
  await page.keyboard.press("Escape");
  await expect(tip).toBeHidden();
  expect(errors).toEqual([]);
});

test.describe("on a touch screen", () => {
  test.use({ hasTouch: true });

  test("shows no tooltips for a tap", async ({ page }) => {
    const errors = await ready(page, "bar.html");
    await barButton(page, "Next page").tap();
    await expect(readout(page)).toHaveText("2/12");
    await page.waitForTimeout(800);
    await expect(bar(page).getByRole("tooltip")).toBeHidden();
    expect(errors).toEqual([]);
  });
});

test.describe("the handle under the rows", () => {
  const handle = (page: Page) => el(page).locator(".gt-i-rows");
  const grand = (page: Page) => el(page).locator("tbody tr:has(> .gt_grand_summary_row)").first();
  // (The last data row on the page)
  const lastData = (page: Page) =>
    el(page).evaluate((node) => {
      const el = node as any;
      const trs = Array.from(node.querySelectorAll<HTMLTableRowElement>("tbody.gt_table_body > tr"));
      const tr = trs.filter((tr) => typeof el.bodyRow(tr) === "number" && tr.getClientRects().length > 0).pop();
      const { top, bottom } = (tr as HTMLTableRowElement).getBoundingClientRect();
      return { top, bottom };
    });
  // The last row shown above the grand summary rows (a data row, or one padding the page)
  const lastRow = (page: Page) =>
    el(page).evaluate((node) => {
      const trs = Array.from(node.querySelectorAll<HTMLTableRowElement>("tbody.gt_table_body > tr"));
      const tr = trs.filter((tr) => tr.getClientRects().length > 0 && tr.querySelector(".gt_grand_summary_row") === null).pop();
      return (tr as HTMLTableRowElement).getBoundingClientRect().bottom;
    });
  const count = async (page: Page) => dataRows(await visible(page)).length;
  // A drag from the middle of the handle, `dy` down (or up), in steps
  const drag = async (page: Page, dy: number) => {
    const at = await box(handle(page));
    const x = (at.left + at.right) / 2;
    const y = (at.top + at.bottom) / 2;
    await page.mouse.move(x, y);
    await page.mouse.down();
    await page.mouse.move(x, y + dy, { steps: 10 });
    await page.mouse.up();
  };
  const rowHeight = async (page: Page) => {
    const { top, bottom } = await lastData(page);
    return bottom - top;
  };

  test("is along the foot of the page's rows, above the grand summary rows", async ({ page }) => {
    const errors = await ready(page, "bar.html");
    const at = await box(handle(page));
    const foot = (at.top + at.bottom) / 2;
    expect(foot).toBeCloseTo(await lastRow(page), 0);
    expect(foot).toBeCloseTo((await box(grand(page))).top, 0);
    const table = await box(el(page).locator("table"));
    expect(at.bottom).toBeLessThan(table.bottom);
    expect(at.left).toBeCloseTo(table.left, 0);
    expect(at.right).toBeCloseTo(table.right, 0);
    await expect(handle(page)).toHaveCSS("cursor", "row-resize");
    expect(errors).toEqual([]);
  });

  test("is dragged down or up for more or fewer rows a page, down to 1, which the reset undoes", async ({ page }) => {
    const errors = await ready(page, "bar.html");
    const reset = barButton(page, "Reset the view");
    const height = await rowHeight(page);
    const count_ = handle(page).locator(".gt-i-rows-count");
    await handle(page).hover();
    await expect(count_).toHaveText("2 rows per page");
    await expect(count_).toHaveCSS("opacity", "1");

    await drag(page, height * 3);
    expect(await count(page)).toBe(5);
    await expect(readout(page)).toHaveText("1/5");
    await expect(handle(page)).toHaveAttribute("aria-valuenow", "5");
    await expect(reset).toBeVisible();
    // (Following the rows)
    expect((await box(handle(page))).top + 6).toBeCloseTo((await box(grand(page))).top, 0);

    // (Not out of the window: Firefox, as Playwright drives it, doesn't end a drag let go there)
    await drag(page, -height * 8);
    expect(await count(page)).toBe(1);
    await expect(readout(page)).toHaveText("1/24");

    await reset.click();
    await expect(reset).toBeHidden();
    expect(await count(page)).toBe(2);
    await expect(readout(page)).toHaveText("1/12");
    expect(errors).toEqual([]);
  });

  test("keeps the page's first row as it's dragged", async ({ page }) => {
    const errors = await ready(page, "bar.html");
    await page.evaluate(() => ((document.querySelector("gt-table") as any).page = 4));
    const first = dataRows(await visible(page))[0];
    await drag(page, (await rowHeight(page)) * 2);
    await expect(readout(page)).toHaveText("2/6");
    expect(dataRows(await visible(page))).toContain(first);
    expect(errors).toEqual([]);
  });

  test("comes after the table and before the bar by Tab, and takes the arrows and Enter", async ({ page }) => {
    const errors = await ready(page, "bar.html");
    await handle(page).focus();
    await expect(handle(page).locator(".gt-i-rows-count")).toHaveCSS("opacity", "1");
    await page.keyboard.press("ArrowDown");
    await expect(readout(page)).toHaveText("1/8");
    await page.keyboard.press("PageDown");
    await expect(readout(page)).toHaveText("1/2");
    await page.keyboard.press("Enter");
    await expect(readout(page)).toHaveText("1/12");
    await tab(page);
    await expect(barButton(page, "Search the table")).toBeFocused();
    await tab(page, true);
    await expect(handle(page)).toBeFocused();
    expect(errors).toEqual([]);
  });

  test("works on a search's rows", async ({ page }) => {
    const errors = await ready(page, "bar.html");
    await barButton(page, "Search the table").click();
    await page.keyboard.type("apricot");
    await expect(readout(page)).toHaveText("1/2");
    await drag(page, await rowHeight(page));
    await expect(readout(page)).toHaveText("1/1");
    expect(await count(page)).toBe(3);
    await expect(handle(page)).toHaveAttribute("aria-valuenow", "3");
    expect(errors).toEqual([]);
  });

  test.describe("on a touch screen", () => {
    test.use({ hasTouch: true });

    test("is dragged by a finger, without scrolling the page", async ({ page, browserName }) => {
      test.skip(browserName !== "chromium", CHROMIUM_TOUCH);
      const errors = await ready(page, "bar.html");
      const at = await box(handle(page));
      expect(at.bottom - at.top).toBeCloseTo(24, 0);
      const height = await rowHeight(page);
      const x = Math.round((at.left + at.right) / 2);
      const y = Math.round((at.top + at.bottom) / 2);
      const cdp = await page.context().newCDPSession(page);
      const touch = (type: "touchStart" | "touchMove" | "touchEnd", points: { x: number; y: number }[]) =>
        cdp.send("Input.dispatchTouchEvent", { type, touchPoints: points });
      await touch("touchStart", [{ x, y }]);
      for (let step = 1; step <= 10; step++) {
        await touch("touchMove", [{ x, y: Math.round(y + (step * height * 2) / 10) }]);
      }
      await touch("touchEnd", []);
      await expect(readout(page)).toHaveText("1/6");
      expect(await page.evaluate(() => window.scrollY)).toBe(0);
      expect(errors).toEqual([]);
    });
  });
});

test.describe("the handle under a body that scrolls", () => {
  const handle = (page: Page) => el(page).locator(".gt-i-height");
  const scroller = (page: Page) => el(page).locator(".gt-i-scroller");
  const tall = async (page: Page) => (await box(scroller(page))).bottom - (await box(scroller(page))).top;
  const query = (page: Page) => new URL(page.url()).search;
  // (The body's foot: the bottom of the scroller, above the clear border around it that keeps
  // GT's space there)
  const foot = (page: Page) =>
    scroller(page).evaluate(
      (div) =>
        div.getBoundingClientRect().bottom -
        (div.style.borderBottomColor === "transparent" ? parseFloat(div.style.borderBottomWidth) : 0),
    );
  const drag = async (page: Page, dy: number) => {
    const at = await box(handle(page));
    const x = (at.left + at.right) / 2;
    const y = (at.top + at.bottom) / 2;
    await page.mouse.move(x, y);
    await page.mouse.down();
    await page.mouse.move(x, y + dy, { steps: 10 });
    await page.mouse.up();
  };

  test("is along the foot of the body, across it, without saying a size", async ({ page }) => {
    const errors = await ready(page, "bar-scroll.html");
    await expect(el(page).locator(".gt-i-rows")).toHaveCount(0);
    const [at, port] = [await box(handle(page)), await box(scroller(page))];
    expect((at.top + at.bottom) / 2).toBeCloseTo(await foot(page), 0);
    expect(at.left).toBeGreaterThanOrEqual(port.left - 1);
    expect(at.right).toBeLessThanOrEqual(port.right + 1);
    expect(await tall(page)).toBeCloseTo(300, 0);
    await expect(handle(page)).toHaveAccessibleName("Table height");
    await expect(handle(page)).toHaveAttribute("aria-valuenow", "300");
    await expect(handle(page).locator(".gt-i-rows-count")).toHaveCount(0);
    expect(errors).toEqual([]);
  });

  test("is dragged for a taller or shorter body, kept in the URL, which the reset undoes", async ({ page }) => {
    const errors = await ready(page, "bar-scroll.html");
    const reset = barButton(page, "Reset the view");
    await expect(reset).toBeHidden();
    await drag(page, 100);
    expect(await tall(page)).toBeCloseTo(400, 0);
    await expect(handle(page)).toHaveAttribute("aria-valuenow", "400");
    await expect.poll(() => query(page)).toBe("?c.height=400");
    await expect(reset).toBeVisible();
    // (Following the body's foot)
    expect(((await box(handle(page))).top + (await box(handle(page))).bottom) / 2).toBeCloseTo(await foot(page), 0);

    // No shorter than the column labels, a row, and the rows stuck to the bottom (with the space
    // above and below them in the container, a border of its own by now)
    // (To the top of the page: Firefox misses a mouse let go outside it)
    await drag(page, -((await box(handle(page))).top + 4));
    const least = await el(page).evaluate((node) => {
      const head = (node.querySelector("thead") as HTMLElement).getBoundingClientRect().height;
      const row = (node.querySelector("tbody td.gt_row") as HTMLElement).getBoundingClientRect().height;
      const scroller = node.querySelector(".gt-i-scroller") as HTMLElement;
      return head + row + (node as any).foot + scroller.offsetHeight - scroller.clientHeight;
    });
    expect(await tall(page)).toBeGreaterThanOrEqual(least - 1);
    expect(await tall(page)).toBeLessThan(least + 4);

    // And no taller than every row
    await handle(page).focus();
    for (let i = 0; i < 5; i++) {
      await page.keyboard.press("PageDown");
    }
    expect(await scroller(page).evaluate((node) => node.scrollHeight - node.clientHeight)).toBeLessThanOrEqual(0);

    await reset.click();
    await expect(reset).toBeHidden();
    expect(await tall(page)).toBeCloseTo(300, 0);
    await expect.poll(() => query(page)).toBe("");
    expect(errors).toEqual([]);
  });

  test("takes the arrows, Page Down and Enter, and its drag is undone", async ({ page }) => {
    const errors = await ready(page, "bar-scroll.html");
    const row = await el(page).evaluate((node) => (node.querySelector("tbody td.gt_row") as HTMLElement).getBoundingClientRect().height);
    await handle(page).focus();
    await page.keyboard.press("ArrowDown");
    expect(await tall(page)).toBeCloseTo(300 + row, 0);
    // (Ten rows up, as far as a row's height)
    await page.keyboard.press("PageUp");
    expect(await tall(page)).toBeLessThan(300 - row);
    await page.keyboard.press("Enter");
    expect(await tall(page)).toBeCloseTo(300, 0);

    await drag(page, 50);
    expect(await tall(page)).toBeCloseTo(350, 0);
    expect(await el(page).evaluate((node) => (node as any).undo())).toBe(true);
    expect(await tall(page)).toBeCloseTo(300, 0);
    expect(await el(page).evaluate((node) => (node as any).bodyMaxHeight)).toBeNull();
    expect(errors).toEqual([]);
  });

  test("keeps the height the URL has", async ({ page }) => {
    const errors = await open(page, "bar-scroll.html");
    await page.goto(`${page.url()}?c.height=200`);
    await expect(el(page)).toHaveAttribute("data-gti-state", "ready");
    expect(await tall(page)).toBeCloseTo(200, 0);
    await expect(barButton(page, "Reset the view")).toBeVisible();
    expect(errors).toEqual([]);
  });

  test.describe("on a touch screen", () => {
    test.use({ hasTouch: true });

    test("is dragged by a finger, without scrolling the page", async ({ page, browserName }) => {
      test.skip(browserName !== "chromium", CHROMIUM_TOUCH);
      const errors = await ready(page, "bar-scroll.html");
      const at = await box(handle(page));
      const x = Math.round((at.left + at.right) / 2);
      const y = Math.round((at.top + at.bottom) / 2);
      const cdp = await page.context().newCDPSession(page);
      const touch = (type: "touchStart" | "touchMove" | "touchEnd", points: { x: number; y: number }[]) =>
        cdp.send("Input.dispatchTouchEvent", { type, touchPoints: points });
      await touch("touchStart", [{ x, y }]);
      for (let step = 1; step <= 10; step++) {
        await touch("touchMove", [{ x, y: y + step * 6 }]);
      }
      await touch("touchEnd", []);
      await expect.poll(() => tall(page)).toBeCloseTo(360, 0);
      expect(await page.evaluate(() => window.scrollY)).toBe(0);
      expect(errors).toEqual([]);
    });
  });
});

test("goes to the page typed in its readout", async ({ page }) => {
  const errors = await ready(page, "bar.html");
  await readout(page).click();
  const input = bar(page).locator(".gt-i-readout-jump input");
  await expect(input).toBeFocused();
  await expect(input).toHaveValue("1");
  await page.keyboard.type("9");
  await page.keyboard.press("Enter");
  expect(await pageOf(page)).toBe(9);
  await expect(readout(page)).toBeFocused();
  await expect(readout(page)).toHaveText("9/12");

  await readout(page).click();
  await page.keyboard.type("4");
  await page.keyboard.press("Escape");
  expect(await pageOf(page)).toBe(9);
  expect(errors).toEqual([]);
});

// Dragging the readout along the bar, through the pages (see `scrubPages()`): on bar.html (12
// pages), scrub-few.html (4 pages, in a container 600px wide), scrub-rtl.html (12 pages, right to
// left) and scrub-many.html (4,500 pages)
test.describe("the readout, dragged along the bar", () => {
  const scrub = (page: Page) => bar(page).locator(".gt-i-scrub");
  const shown = (page: Page) => scrub(page).locator(".gt-i-scrub-page");
  const mark = (page: Page, selector: string) => scrub(page).locator(selector);
  const middle = async (locator: Locator) => {
    const { left, right, top, bottom } = await box(locator);
    return { x: (left + right) / 2, y: (top + bottom) / 2 };
  };
  // (The mouse pressed on the readout, and moved far enough along to start the drag)
  const press = async (page: Page, dx = 10) => {
    const { x, y } = await middle(readout(page));
    await page.mouse.move(x, y);
    await page.mouse.down();
    await page.mouse.move(x + dx, y, { steps: 2 });
    return { x, y };
  };
  const pageEvents = (page: Page) =>
    page.evaluate(() => {
      const pages: number[] = [];
      (window as any).pages = pages;
      document.querySelector("gt-table")?.addEventListener("gt-table-page", (event) => pages.push((event as CustomEvent).detail.page));
    });

  test("goes a page a dot over the bar, the table following, and changes the page once let go", async ({ page }) => {
    const errors = await ready(page, "bar.html");
    await pageEvents(page);
    const { x, y } = await middle(readout(page));
    await page.mouse.move(x, y);
    await page.mouse.down();
    await page.mouse.move(x + 4, y);
    await expect(scrub(page)).toHaveCount(0);
    await page.mouse.move(x + 10, y);
    await expect(scrub(page)).toHaveAttribute("data-gti-scrub", "dots");
    await expect(scrub(page)).toHaveAttribute("aria-hidden", "true");
    await expect(mark(page, ".gt-i-scrub-dot")).toHaveCount(11);
    expect((await box(scrub(page))).bottom).toBeLessThan((await box(bar(page))).top);
    // (The bar's ends are its pages' ends, the first named and the last)
    const names = await mark(page, ".gt-i-scrub-name").allTextContents();
    expect(names[names.length - 1]).toBe("12");

    const dot = await middle(mark(page, '.gt-i-scrub-dot[data-gti-page="4"]'));
    await page.mouse.move(dot.x, y, { steps: 4 });
    await expect(shown(page)).toHaveText("4+3");
    expect((await middle(mark(page, ".gt-i-scrub-thumb"))).x).toBeCloseTo(dot.x, 0);
    await expect(readout(page)).toHaveText("4/12");
    expect(await page.evaluate(() => (window as any).pages)).toEqual([]);
    await page.mouse.up();
    await expect(scrub(page)).toHaveCount(0);
    expect(await pageOf(page)).toBe(4);
    // (Without the jump the click would open, and one change)
    await expect(bar(page).locator(".gt-i-readout-jump")).toBeHidden();
    expect(await page.evaluate(() => (window as any).pages)).toEqual([4]);
    await expect(el(page).locator(".gt-i-live")).toHaveText("Page 4 of 12");

    // From the page it's on, back
    await press(page, -10);
    await expect(shown(page)).toHaveText("3−1");
    await page.mouse.up();
    expect(await pageOf(page)).toBe(3);
    expect(errors).toEqual([]);
  });

  test("goes back to the page it started at on Escape, and still opens the jump on a click", async ({ page }) => {
    const errors = await ready(page, "bar.html");
    const { x, y } = await press(page);
    await page.mouse.move(x + 40, y, { steps: 4 });
    await expect(readout(page)).not.toHaveText("1/12");
    await page.keyboard.press("Escape");
    await expect(scrub(page)).toHaveCount(0);
    await expect(readout(page)).toHaveText("1/12");
    await page.mouse.move(x + 60, y, { steps: 2 });
    await expect(scrub(page)).toHaveCount(0);
    await page.mouse.up();
    expect(await pageOf(page)).toBe(1);
    await expect(bar(page).locator(".gt-i-readout-jump")).toBeHidden();

    // (A click that moves a little is still one)
    await page.mouse.move(x, y);
    await page.mouse.down();
    await page.mouse.move(x + 3, y);
    await page.mouse.up();
    await expect(bar(page).locator(".gt-i-readout-jump input")).toBeFocused();
    expect(errors).toEqual([]);
  });

  test("has its dots as far apart as they fit, up to 40px, with every page named", async ({ page }) => {
    const errors = await ready(page, "scrub-few.html");
    await press(page);
    await expect(scrub(page)).toHaveAttribute("data-gti-scrub", "dots");
    const [two, three] = await Promise.all(["2", "3"].map((n) => middle(mark(page, `.gt-i-scrub-dot[data-gti-page="${n}"]`))));
    expect((three?.x ?? 0) - (two?.x ?? 0)).toBeCloseTo(40, 0);
    await expect(mark(page, ".gt-i-scrub-name")).toHaveText(["2", "3", "4"]);
    await page.mouse.up();
    expect(errors).toEqual([]);
  });

  test("goes along a curve through thousands of pages, a page at a time near where it started", async ({ page }) => {
    const errors = await ready(page, "scrub-many.html");
    const { y } = await press(page);
    await expect(scrub(page)).toHaveAttribute("data-gti-scrub", "curve");
    await expect(mark(page, ".gt-i-scrub-dot")).toHaveCount(0);
    expect(await mark(page, ".gt-i-scrub-tick[data-gti-pages]").evaluateAll((ticks) => ticks.map((tick) => (tick as HTMLElement).dataset.gtiPages))).toEqual([
      "1",
      "10",
      "100",
      "1000",
    ]);
    const names = await mark(page, ".gt-i-scrub-name").allTextContents();
    expect(names[names.length - 1]).toBe("4,500");
    const one = await middle(mark(page, '.gt-i-scrub-tick[data-gti-pages="1"]'));
    const origin = await middle(mark(page, ".gt-i-scrub-origin"));
    expect(one.x - origin.x).toBeCloseTo(8, 0);
    await page.mouse.move(one.x, y);
    await expect(shown(page)).toHaveText("2+1");
    const hundred = await middle(mark(page, '.gt-i-scrub-tick[data-gti-pages="100"]'));
    await page.mouse.move(hundred.x, y);
    // (About 100 pages on, as the mouse is at a whole pixel in some browsers: within a pixel, which
    // is about 9 pages there)
    await expect(shown(page)).toHaveText(/^\d+\+(9\d|10\d|110)$/);
    const at = ((await shown(page).locator("b").textContent()) ?? "").replace(",", "");
    await expect(readout(page)).toHaveText(`${at}/4,500`);
    // (To the last page at the bar's end, and past it)
    await page.mouse.move((await box(bar(page))).right + 50, y, { steps: 4 });
    await expect(shown(page)).toHaveText("4,500+4,499");
    await page.mouse.up();
    expect(await pageOf(page)).toBe(4500);

    // (Back, from the page it's on: the other way along its own curve)
    await press(page, -10);
    await expect(mark(page, ".gt-i-scrub-name").last()).toHaveText("1");
    await page.mouse.move((await box(bar(page))).left - 50, y, { steps: 4 });
    await expect(shown(page)).toHaveText("1−4,499");
    await page.mouse.up();
    expect(await pageOf(page)).toBe(1);
    expect(errors).toEqual([]);
  });

  test("goes ahead to the left in a table right to left", async ({ page }) => {
    const errors = await ready(page, "scrub-rtl.html");
    const { x, y } = await press(page, -10);
    const dot = await middle(mark(page, '.gt-i-scrub-dot[data-gti-page="3"]'));
    expect(dot.x).toBeLessThan(x);
    await page.mouse.move(dot.x, y, { steps: 2 });
    await expect(shown(page)).toHaveText("3+2");
    await page.mouse.up();
    expect(await pageOf(page)).toBe(3);
    expect(errors).toEqual([]);
  });

  test.describe("on a touch screen", () => {
    test.use({ hasTouch: true });

    test("is dragged by a finger, without scrolling the page", async ({ page, browserName }) => {
      test.skip(browserName !== "chromium", CHROMIUM_TOUCH);
      const errors = await ready(page, "bar.html");
      const { x, y } = await middle(readout(page));
      const cdp = await page.context().newCDPSession(page);
      const touch = (type: "touchStart" | "touchMove" | "touchEnd", points: { x: number; y: number }[]) =>
        cdp.send("Input.dispatchTouchEvent", { type, touchPoints: points });
      await touch("touchStart", [{ x: Math.round(x), y: Math.round(y) }]);
      await touch("touchMove", [{ x: Math.round(x) + 10, y: Math.round(y) }]);
      await expect(scrub(page)).toHaveAttribute("data-gti-scrub", "dots");
      const dot = await middle(mark(page, '.gt-i-scrub-dot[data-gti-page="3"]'));
      for (let step = 1; step <= 4; step++) {
        await touch("touchMove", [{ x: Math.round(x + ((dot.x - x) * step) / 4), y: Math.round(y) }]);
      }
      await expect(shown(page)).toHaveText("3+2");
      await touch("touchEnd", []);
      await expect(scrub(page)).toHaveCount(0);
      expect(await pageOf(page)).toBe(3);
      await expect(bar(page).locator(".gt-i-readout-jump")).toBeHidden();
      expect(await page.evaluate(() => [window.scrollX, window.scrollY])).toEqual([0, 0]);
      await cdp.detach();
      expect(errors).toEqual([]);
    });
  });
});

test("keeps its page controls in place as the page and readout change", async ({ page }) => {
  await ready(page, "bar.html");
  // (Across: the table's height changes with the structural rows on a page)
  const at = async () =>
    Promise.all(
      ["Previous page", "Next page"].map(async (name) => {
        const { left, right } = await box(barButton(page, name));
        return { left, right };
      }),
    );
  const first = await at();
  await page.evaluate(() => ((document.querySelector("gt-table") as any).page = 12));
  await expect(readout(page)).toHaveText("12/12");
  expect(await at()).toEqual(first);
  await readout(page).click();
  expect(await at()).toEqual(first);
});

test("is at least 300px wide, centered under a narrower table", async ({ page }) => {
  const errors = await ready(page, "bar-narrow.html");
  const table = await box(el(page).locator("table"));
  const shown = await box(bar(page));
  expect(table.width).toBeLessThan(300);
  expect(shown.width).toBeCloseTo(300, 0);
  expect((shown.left + shown.right) / 2).toBeCloseTo((table.left + table.right) / 2, 0);
  await expect(readout(page)).toHaveText("1/12");
  expect(errors).toEqual([]);
});

test("gives a narrow bar's room to the open search", async ({ page }) => {
  const errors = await ready(page, "bar-container.html");
  expect((await box(bar(page))).width).toBeCloseTo(300, 0);
  await expect(pages(page)).toBeVisible();
  await barButton(page, "Search the table").click();
  await expect(pages(page)).toBeHidden();
  expect((await box(field(page))).width).toBeGreaterThan(250);
  await page.keyboard.press("Escape");
  await expect(pages(page)).toBeVisible();
  expect(errors).toEqual([]);
});

test("has the page's font size under a monospace table, and folds as wide", async ({ page }) => {
  // (Not the platform's monospace size, smaller, which a lone `monospace` would give it)
  const errors = await ready(page, "collapse.html");
  const size = (locator: Locator) => locator.evaluate((node) => getComputedStyle(node).fontSize);
  expect(await size(bar(page))).toBe(await size(el(page)));
  await expect(bar(page)).toHaveAttribute("data-gti-narrow", "");
  expect(errors).toEqual([]);
});

test("folds a bar with little room, not one under a narrow table with room", async ({ page }) => {
  const errors = await ready(page, "bar-narrow.html");
  // (As narrow as the bar in a narrow container, but with room, so not marked to fold: see the
  // sheet's tests for what folds)
  expect((await box(bar(page))).width).toBeCloseTo(300, 0);
  await expect(bar(page)).not.toHaveAttribute("data-gti-narrow");
  await page.locator("body").evaluate((body) => (body.style.width = "300px"));
  await expect(bar(page)).toHaveAttribute("data-gti-narrow", "");
  await page.locator("body").evaluate((body) => (body.style.width = ""));
  await expect(bar(page)).not.toHaveAttribute("data-gti-narrow");
  expect(errors).toEqual([]);
});

test("outlines every line of its controls, where they still take more than one", async ({ page }) => {
  // (With undo and redo, in a body too narrow for them on one line)
  const errors = await ready(page, "bar-scroll-pages.html");
  const outline = () =>
    bar(page).evaluate((node) => {
      const { top, bottom } = node.getBoundingClientRect();
      const style = getComputedStyle(node, "::before");
      return { top: top + parseFloat(style.top), bottom: bottom - parseFloat(style.bottom) };
    });
  const line = async () => {
    const [search, info] = await Promise.all([box(barButton(page, "Search the table")), box(barButton(page, "Table info"))]);
    return { search, info };
  };
  let { search, info } = await line();
  expect(info.top).toBeCloseTo(search.top, 0);
  expect((await outline()).top).toBeCloseTo(search.top, 0);
  await page.locator("body").evaluate((body) => (body.style.width = "200px"));
  await expect.poll(async () => (await line()).info.top - (await line()).search.top).toBeGreaterThan(20);
  ({ search, info } = await line());
  // (From the first line's top to the last's bottom)
  await expect.poll(async () => (await outline()).top).toBeCloseTo(search.top, 0);
  expect((await outline()).bottom).toBeCloseTo(info.bottom, 0);
  // (And one line again, with room)
  await page.locator("body").evaluate((body) => (body.style.width = ""));
  await expect.poll(async () => Math.round((await outline()).top - (await line()).info.top)).toBe(0);
  // (Narrow enough to wrap, the table is stacked, and it's unstacked as it's laid out with room,
  // which the observer doing so reports as a loop: Safari logs it, as in stack.spec.ts)
  expect(errors.filter((error) => !error.startsWith("ResizeObserver loop"))).toEqual([]);
});

test("sticks to the bottom of the view for a table of every row", async ({ page }) => {
  await page.setViewportSize({ width: 1000, height: 400 });
  const errors = await ready(page, "bar-sticky.html");
  await expect(pages(page)).toBeHidden();
  await expect(bar(page)).toHaveAttribute("data-gti-stick", "");
  const shown = await box(bar(page));
  expect(shown.bottom).toBeLessThanOrEqual(400);
  expect((await box(el(page).locator("table"))).bottom).toBeGreaterThan(400);
  // Over the rows, with a fill
  expect(await bar(page).evaluate((node) => getComputedStyle(node).backgroundColor)).not.toBe("rgba(0, 0, 0, 0)");

  // And, scrolled past the table, below it
  // (Firefox scrolls by a wheel slowly, a line at a time)
  await page.evaluate(() => window.scrollTo(0, document.documentElement.scrollHeight));
  await expect
    .poll(async () => (await box(bar(page))).top - (await box(el(page).locator("table"))).bottom)
    .toBeGreaterThanOrEqual(-1);
  expect(errors).toEqual([]);
});

test("fills its sticky bar again as the page's colors change", async ({ page }) => {
  const errors = await ready(page, "bar-sticky.html");
  await expect(bar(page)).toHaveAttribute("data-gti-stick", "");
  const fill = () => bar(page).evaluate((node) => getComputedStyle(node).backgroundColor);
  await page.addStyleTag({
    content:
      "@media (prefers-color-scheme: dark) { html { background-color: rgb(34, 34, 34); } }\n" +
      "body { transition: background-color 0.15s; }\nbody.dark { background-color: rgb(17, 17, 17); }",
  });
  // With the system's scheme
  await page.emulateMedia({ colorScheme: "dark" });
  await expect.poll(fill).toBe("rgb(34, 34, 34)");
  // With a theme's toggle (a class on <body>), whose background fades in
  await page.locator("body").evaluate((body) => body.classList.add("dark"));
  await expect.poll(fill).toBe("rgb(17, 17, 17)");
  await page.locator("body").evaluate((body) => body.classList.remove("dark"));
  await expect.poll(fill).toBe("rgb(34, 34, 34)");
  expect(errors).toEqual([]);
});

test("keeps its room before hydration, so that what's below doesn't move", async ({ page }) => {
  const errors = await open(page, "bar-late.html");
  const gap = () =>
    page.evaluate(() => {
      const table = (document.querySelector("gt-table table") as HTMLElement).getBoundingClientRect();
      return (document.getElementById("after") as HTMLElement).getBoundingClientRect().top - table.bottom;
    });
  const before = await gap();
  await page.addScriptTag({ path: RUNTIME });
  await expect(el(page)).toHaveAttribute("data-gti-state", "ready");
  await expect(bar(page)).toBeVisible();
  expect(Math.abs((await gap()) - before)).toBeLessThan(1);
  expect(errors).toEqual([]);
});
