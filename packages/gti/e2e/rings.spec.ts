import { expect, type Page, test } from "@playwright/test";
import { ready, tab } from "./helpers";

// A GTI table with its control bar, and a published table with a search above it and page controls
// below it, each in a container narrower than the table that scrolls sideways (and so cuts off
// what's outside it), as a Quarto page's cell output does.

const el = (page: Page) => page.locator("gt-table");

/**
 * How far the focus ring of what has focus (or of the field it's in), and the bar's outline and its
 * glow, reach out of the container that scrolls the table: 0, where they're all in it.
 */
const cut = (page: Page) =>
  page.evaluate(() => {
    const clip = (document.querySelector("div[style*='overflow-x']") as Element).getBoundingClientRect();
    const out = (left: number, right: number) => Math.max(0, clip.left - left, right - clip.right);
    let worst = 0;
    for (let node = document.activeElement; node !== null && node.localName !== "gt-table"; node = node.parentElement) {
      const style = getComputedStyle(node);
      if (style.outlineStyle !== "none") {
        const reach = parseFloat(style.outlineWidth) + parseFloat(style.outlineOffset);
        const { left, right } = node.getBoundingClientRect();
        worst = Math.max(worst, out(left - reach, right + reach));
      }
    }
    const bar = document.querySelector(".gt-i-bar");
    if (bar !== null) {
      const style = getComputedStyle(bar, "::before");
      // (A shadow's spread is its fourth length)
      const spread = parseFloat(style.boxShadow.match(/-?[\d.]+px/g)?.[3] ?? "0");
      const { left, right } = bar.getBoundingClientRect();
      worst = Math.max(worst, out(left + parseFloat(style.left) - spread, right - parseFloat(style.right) + spread));
    }
    return worst;
  });

/** Tab (up to 30 times) to the control named so (by its label, or its text). */
async function tabTo(page: Page, name: string): Promise<void> {
  for (let i = 0; i < 30; i++) {
    const named = await page.evaluate(() => {
      const node = document.activeElement;
      return node?.getAttribute("aria-label") ?? node?.textContent?.trim() ?? null;
    });
    if (named === name) {
      return;
    }
    await tab(page);
  }
  throw new Error(`no control named ${name}`);
}

test("keeps the bar's rings, and its outline's glow, in a container that cuts off what's outside it", async ({ page }) => {
  const errors = await ready(page, "rings-bar.html");
  const outer = await page.locator("div[style*='overflow-x']").boundingBox();
  // (As wide as the container, the table scrolling in it)
  expect((await el(page).locator(".gt-i-bar").boundingBox())?.width).toBeCloseTo(outer?.width ?? 0, 0);
  expect(await cut(page)).toBeLessThan(0.5);

  // The open search's field, at the bar's start, and the outline, in the accent color with a glow
  // while the table has focus
  await el(page).getByRole("button", { name: "Search the table", exact: true }).click();
  await expect(el(page).locator("input.gt-i-search")).toBeFocused();
  expect(await el(page).locator(".gt-i-bar").evaluate((node) => getComputedStyle(node, "::before").boxShadow)).not.toBe("none");
  expect(await cut(page)).toBeLessThan(0.5);

  // The info button, at its end
  await tabTo(page, "Table info");
  expect(await page.evaluate(() => getComputedStyle(document.activeElement as Element).outlineStyle)).not.toBe("none");
  expect(await cut(page)).toBeLessThan(0.5);
  expect(errors).toEqual([]);
});

test("keeps the search's ring, and the page controls', in a container that cuts off what's outside it", async ({ page }) => {
  const errors = await ready(page, "rings-pager.html");
  // The search, at the toolbar's end
  await el(page).locator("input.gt-i-search").focus();
  expect(await page.evaluate(() => getComputedStyle(document.activeElement as Element).outlineStyle)).not.toBe("none");
  expect(await cut(page)).toBeLessThan(0.5);

  // The next page's button, at the page controls' end
  await el(page).locator("nav.gt-i-pager").getByRole("button", { name: "Page 2", exact: true }).focus();
  await tabTo(page, "Next");
  expect(await page.evaluate(() => getComputedStyle(document.activeElement as Element).outlineStyle)).not.toBe("none");
  expect(await cut(page)).toBeLessThan(0.5);
  expect(errors).toEqual([]);
});
