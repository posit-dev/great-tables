import { expect, type Locator, type Page, test } from "@playwright/test";
import { ready } from "./helpers";

// GTI tables of 240 films, 8 to a page (30 pages), in a container up to 560px wide, stacked below
// 420px: their rows as many lines tall as all but the tallest 5% of them need (`wrap="auto"`); two
// lines tall; wrapped freely; without pages; grouped by year; and one line tall, the titles links.
// Each is followed by a paragraph.

const el = (page: Page) => page.locator("gt-table");
const tbody = (page: Page) => el(page).locator("tbody");
const readout = (page: Page) => el(page).locator(".gt-i-bar button.gt-i-readout");
const title = (page: Page, text: string) => el(page).locator('tbody td[headers~="f-title"]', { hasText: text });
const tip = (page: Page) => el(page).locator(".gt-i-cell-tip");
const LONG = "The Captive Heart, a title long enough to wrap to more lines than any other film's";

// The body's height on each page, and the cells whose text is cut at their last line (the page and
// the text)
const pagesOf = (page: Page) =>
  el(page).evaluate((node: any) => {
    const body = node.querySelector("tbody") as HTMLElement;
    const heights: number[] = [];
    const cut: string[] = [];
    for (let p = 1; p <= node.pageCount; p++) {
      node.page = p;
      heights.push(Math.round(body.getBoundingClientRect().height));
      for (const box of body.querySelectorAll("tr:not([hidden]) .gt-i-lines")) {
        if (box.scrollHeight > box.clientHeight + 1) cut.push(`${p}: ${box.textContent}`);
      }
    }
    node.page = 1;
    return { heights, cut };
  });

const lines = (page: Page) => el(page).evaluate((node) => (node as HTMLElement).style.getPropertyValue("--gt-i-lines"));

// The number of lines a cell's text shows
const linesShown = (cell: Locator) =>
  cell.evaluate((td) => {
    // (A line's height, as 1lh is, where "normal" line height has no length to read)
    const line = document.createElement("div");
    line.style.cssText = "position: absolute; height: 1lh";
    td.append(line);
    const height = line.getBoundingClientRect().height;
    line.remove();
    // (The box the text's cut in, or the text)
    const box = td.querySelector(".gt-i-lines");
    const range = document.createRange();
    range.selectNodeContents(td);
    return Math.round((box?.clientHeight ?? range.getBoundingClientRect().height) / height);
  });

test("has its rows as many lines tall on every page, the last one too, cutting a few cells' text at the last line", async ({ page }) => {
  const errors = await ready(page, "lines.html");
  await expect(el(page)).toHaveAttribute("data-gti-lines", "");
  expect(await lines(page)).toBe("2");
  const { heights, cut } = await pagesOf(page);
  expect(heights).toHaveLength(30);
  expect(new Set(heights).size).toBe(1);
  // (No more than 5% of the rows, the long title among them)
  expect(cut.length).toBeGreaterThan(0);
  expect(cut.length).toBeLessThanOrEqual(12);
  expect(cut).toContain(`1: ${LONG}`);
  expect(await linesShown(title(page, LONG))).toBe(2);
  // (And its text is all there, for the clipboard and the tooltip)
  await expect(title(page, LONG)).toHaveText(LONG);
  expect(errors).toEqual([]);
});

test("shows a cut cell's whole text in a tooltip", async ({ page }) => {
  const errors = await ready(page, "lines.html");
  await title(page, LONG).hover();
  await expect(tip(page)).toBeVisible();
  await expect(tip(page)).toHaveText(LONG);
  // Not for a cell that isn't cut
  await title(page, "The Lovers").first().hover();
  await expect(tip(page)).toBeHidden();
  await page.waitForTimeout(700);
  await expect(tip(page)).toBeHidden();
  expect(errors).toEqual([]);
});

test.describe("on a touch screen", () => {
  test.use({ hasTouch: true, isMobile: true });

  test("shows a cut cell's whole text in a tooltip as it's tapped", async ({ page }) => {
    const errors = await ready(page, "lines.html");
    await title(page, LONG).tap();
    await expect(tip(page)).toHaveText(LONG);
    await title(page, LONG).tap();
    await expect(tip(page)).toBeHidden();
    expect(errors).toEqual([]);
  });
});

test("has its rows as many lines tall as it's given", async ({ page }) => {
  const errors = await ready(page, "lines-two.html");
  expect(await lines(page)).toBe("2");
  const { heights, cut } = await pagesOf(page);
  expect(new Set(heights).size).toBe(1);
  expect(cut).toContain(`1: ${LONG}`);
  expect(await linesShown(title(page, LONG))).toBe(2);
  expect(errors).toEqual([]);
});

test("one line tall, underlines a link within its line, where the box its text is cut in doesn't hide the underline", async ({ page }) => {
  // (`fmt_url()` draws the underline under the text's descenders, below the line)
  const errors = await ready(page, "lines-links.html");
  expect(await lines(page)).toBe("1");
  const box = title(page, "The Lovers").first().locator(".gt-i-lines");
  const link = box.locator("a");
  await expect(link).toHaveCSS("text-decoration-line", "underline");
  await expect(link).toHaveCSS("text-underline-position", "auto");
  // (The underline's to be seen: the link looks different without it)
  const shown = await link.screenshot();
  await link.evaluate((a) => a.style.setProperty("text-decoration-line", "none"));
  expect((await link.screenshot()).equals(shown)).toBe(false);
  expect(errors).toEqual([]);
});

test("has its rows as many lines tall on a page whose cells are border-box", async ({ page }) => {
  // (Where a cell's height has its padding in it)
  const errors = await ready(page, "lines-border-box.html");
  expect(await lines(page)).toBe("2");
  const { heights } = await pagesOf(page);
  expect(new Set(heights).size).toBe(1);
  // (A row of one line as tall as one of two)
  const rows = await tbody(page)
    .locator("tr.gt-i-row:not([hidden])")
    .evaluateAll((trs) => trs.map((tr) => Math.round(tr.getBoundingClientRect().height)));
  expect(rows).toHaveLength(8);
  expect(Math.max(...rows) - Math.min(...rows)).toBeLessThanOrEqual(1);
  expect(errors).toEqual([]);
});

test("grouped, has every page as tall, full or not, with a group's heading or two, a search's and another size's too", async ({ page }) => {
  const errors = await ready(page, "lines-groups.html");
  const headings = el(page).locator("tbody tr.gt_group_heading_row:not([hidden])");
  // (The first page, full, has one heading, which a later one has two of)
  await expect(headings).toHaveCount(1);
  await expect(tbody(page).locator("tr.gt-i-filler")).toHaveCount(1);
  const { heights } = await pagesOf(page);
  expect(heights).toHaveLength(30);
  expect(new Set(heights).size).toBe(1);

  await el(page).evaluate((node: any) => (node.search = "an"));
  const found = (await pagesOf(page)).heights;
  expect(found.length).toBeGreaterThan(1);
  expect(found.length).toBeLessThan(30);
  expect(new Set(found)).toEqual(new Set(heights));

  await el(page).evaluate((node: any) => {
    node.search = "";
    node.pageSize = 5;
  });
  const five = (await pagesOf(page)).heights;
  expect(five).toHaveLength(48);
  expect(new Set(five).size).toBe(1);
  expect(errors).toEqual([]);
});

test("stacked, has cards as tall as their text, and rows as many lines tall again once it isn't", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 900 });
  const errors = await ready(page, "lines.html");
  await expect(el(page)).not.toHaveAttribute("data-gti-lines");
  expect(await lines(page)).toBe("");
  const { heights, cut } = await pagesOf(page);
  expect(new Set(heights).size).toBeGreaterThan(1);
  expect(cut).toEqual([]);
  expect(await linesShown(title(page, LONG))).toBeGreaterThan(2);

  await page.setViewportSize({ width: 1280, height: 900 });
  await expect(el(page)).toHaveAttribute("data-gti-lines", "");
  expect(await lines(page)).toBe("2");
  expect(new Set((await pagesOf(page)).heights).size).toBe(1);
  expect(errors).toEqual([]);
});

test("wrapped freely, has its rows as tall as their text", async ({ page }) => {
  const errors = await ready(page, "lines-free.html");
  await expect(el(page)).not.toHaveAttribute("data-gti-lines");
  expect(await lines(page)).toBe("");
  const { heights, cut } = await pagesOf(page);
  expect(new Set(heights).size).toBeGreaterThan(1);
  expect(cut).toEqual([]);
  expect(await linesShown(title(page, LONG))).toBeGreaterThan(2);
  expect(errors).toEqual([]);
});

test("without pages, has its rows as tall as their text", async ({ page }) => {
  const errors = await ready(page, "lines-unpaged.html");
  await expect(el(page)).not.toHaveAttribute("data-gti-lines");
  expect(await lines(page)).toBe("");
  expect(await linesShown(title(page, LONG))).toBeGreaterThan(2);
  expect(errors).toEqual([]);
});

test("wrapped freely, keeps what's below it in place while the readout's dragged through shorter pages, and lets it go once let go", async ({
  page,
}) => {
  const errors = await ready(page, "lines-free.html");
  const after = page.locator("#after");
  const top = () => after.evaluate((node) => node.getBoundingClientRect().top);
  const start = await top();
  const first = await tbody(page).evaluate((node) => Math.round(node.getBoundingClientRect().height));
  const box = await readout(page).boundingBox();
  const x = (box?.x ?? 0) + (box?.width ?? 0) / 2;
  const y = (box?.y ?? 0) + (box?.height ?? 0) / 2;
  await page.mouse.move(x, y);
  await page.mouse.down();
  await page.mouse.move(x + 10, y, { steps: 2 });
  const tops: number[] = [];
  const heights: number[] = [];
  const margins: number[] = [];
  for (let dx = 20; dx <= 200; dx += 20) {
    await page.mouse.move(x + dx, y);
    tops.push(await top());
    heights.push(await tbody(page).evaluate((node) => Math.round(node.getBoundingClientRect().height)));
    margins.push(await el(page).locator("table").evaluate((node) => parseFloat(getComputedStyle(node).marginBottom)));
  }
  await expect(readout(page)).not.toHaveText("1/30");
  // (Through pages shorter than the first)
  expect(Math.min(...heights)).toBeLessThan(first);
  // (The table held as tall as it was, by a margin below it)
  for (const at of tops) expect(at).toBeGreaterThanOrEqual(start - 0.5);
  expect(Math.max(...margins)).toBeGreaterThan(0);
  await page.mouse.up();
  await expect(el(page).locator("table")).toHaveCSS("margin-bottom", "0px");
  expect(errors).toEqual([]);
});
