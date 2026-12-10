import { expect, type Page, test, type TestInfo } from "@playwright/test";
import { readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

// GT's themed tables, as the CSS variables draw them against the same tables as literal CSS (which
// is what GT drew before themes): the two must be pixel for pixel the same, and a table must go
// dark with the page's color scheme, or the host's theme, as designed. No pictures are kept, as fonts
// are drawn differently from one platform to the next: each test draws its reference itself.

const fixtures = join(dirname(fileURLToPath(import.meta.url)), ".fixtures", "theme");

const TABLES = ["plain", "stylized", "themed", "navy"];
// (A table with its own background colors, which "auto" mode leaves light, is left out of the tests of what goes dark)
const SWITCHING = ["plain", "themed", "navy"];
// (A table with colors written on its cells draws them as written in dark, so it is the same as its literal CSS only in light)
const CELLS = "cells";
// (A table with border colors set for both modes blends them in dark, so it is the same as its literal CSS only in light)
const BLENDED = ["stylized"];

type Scheme = "light" | "dark";
type Host = { body?: string; html?: string };
type PageParts = Host & { head?: string; around?: [string, string] };

// (A page that follows the reader's preference, as the pages GT makes do)
const FOLLOWS = { head: "<style>:root { color-scheme: light dark }</style>" };

const DARK: Host[] = [
  { body: 'data-jp-theme-light="false"' },
  { body: 'class="vscode-dark"' },
  { body: 'class="vscode-high-contrast"' },
  { body: 'class="quarto-dark"' },
  { html: 'data-bs-theme="dark"' },
  { body: 'class="dark-theme" data-theme="dark"' },
];
const LIGHT: Host[] = [
  { body: 'data-jp-theme-light="true"' },
  { body: 'class="vscode-light"' },
  { body: 'class="vscode-high-contrast vscode-high-contrast-light"' },
  { body: 'class="quarto-light"' },
  { html: 'data-bs-theme="light"' },
  { body: 'class="light-theme" data-theme="light"' },
];

const fragment = (name: string) => readFileSync(join(fixtures, `${name}.html`), "utf-8");

const pageHtml = ({ body = "", html = "", head = "", around = ["", ""] }: PageParts, content: string) =>
  `<!doctype html><html ${html}><head><meta charset="utf-8">${head}</head><body ${body}>${around[0]}${content}${around[1]}</body></html>`;

/** A table fragment (`<table>.<variant>`) in a page with the given `<html>` and `<body>` attributes and `<head>` (and elements around it), as a picture. */
async function shot(page: Page, name: string, { scheme, ...parts }: PageParts & { scheme: Scheme }): Promise<Buffer> {
  await page.emulateMedia({ colorScheme: scheme });
  await page.setContent(pageHtml(parts, fragment(name)));
  return page.locator(".gt_table").screenshot();
}

async function expectSame(a: Buffer, b: Buffer, testInfo: TestInfo, label = ""): Promise<void> {
  const same = a.equals(b);
  if (!same) {
    await testInfo.attach(`${label}-actual.png`, { body: a, contentType: "image/png" });
    await testInfo.attach(`${label}-expected.png`, { body: b, contentType: "image/png" });
  }
  expect(same, `${label}: the table isn't drawn as its literal CSS is`).toBe(true);
}

const lowContrast = (page: Page) =>
  page.evaluate(() => {
    // (An engine may serialize a mixed color as `color(srgb r g b)`, with channels from 0 to 1)
    const rgb = (s: string) => {
      const n = (s.match(/[\d.]+/g) ?? []).map(Number);
      return s.startsWith("color(srgb") ? n.map((v, i) => (i < 3 ? v * 255 : v)) : n;
    };
    const lum = ([r, g, b]: number[]) =>
      [r, g, b]
        .map((v) => (v as number) / 255)
        .map((v) => (v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4))
        .reduce((sum, v, i) => sum + v * [0.2126, 0.7152, 0.0722][i]!, 0);
    const background = (el: Element | null): number[] => {
      for (; el; el = el.parentElement) {
        const c = rgb(getComputedStyle(el).backgroundColor);
        if (c.length === 3 || c[3] === 1) return c;
      }
      return [255, 255, 255];
    };
    return [...document.querySelectorAll(".gt_table th, .gt_table td")]
      .filter((el) => el.textContent?.trim())
      .map((el) => {
        const [hi, lo] = [lum(rgb(getComputedStyle(el).color)), lum(background(el))].sort((a, b) => b - a);
        return { text: el.textContent!.trim().slice(0, 20), ratio: (hi! + 0.05) / (lo! + 0.05) };
      })
      .filter((cell) => cell.ratio < 4.5);
  });

test("variables render as today's CSS", async ({ page }, testInfo) => {
  for (const table of [...TABLES, CELLS]) {
    const auto = await shot(page, `${table}.auto`, { scheme: "light" });
    const literal = await shot(page, `${table}.light-literal`, { scheme: "light" });
    await expectSame(auto, literal, testInfo, table);
  }
});

test("a page that follows the preference takes the table with it", async ({ page }, testInfo) => {
  for (const table of SWITCHING) {
    for (const scheme of ["light", "dark"] as const) {
      const auto = await shot(page, `${table}.auto`, { scheme, ...FOLLOWS });
      const literal = await shot(page, `${table}.${scheme}-literal`, { scheme, ...FOLLOWS });
      await expectSame(auto, literal, testInfo, `${table} ${scheme}`);
    }
  }
});

test("a page with no color scheme keeps the table light under a dark preference", async ({ page }, testInfo) => {
  for (const table of [...SWITCHING, CELLS]) {
    const auto = await shot(page, `${table}.auto`, { scheme: "dark" });
    const literal = await shot(page, `${table}.light-literal`, { scheme: "dark" });
    await expectSame(auto, literal, testInfo, table);
  }
});

test("a dark page takes the table with it under a light preference", async ({ page }, testInfo) => {
  const dark = { head: "<style>:root { color-scheme: dark }</style>" };
  for (const table of SWITCHING) {
    const auto = await shot(page, `${table}.auto`, { scheme: "light", ...dark });
    const literal = await shot(page, `${table}.dark-literal`, { scheme: "light", ...dark });
    await expectSame(auto, literal, testInfo, table);
  }
});

test("a dark host wins over a light preference", async ({ page }, testInfo) => {
  for (const table of SWITCHING) {
    const literal = await shot(page, `${table}.dark-literal`, { scheme: "light" });
    for (const host of DARK) {
      const auto = await shot(page, `${table}.auto`, { scheme: "light", ...host });
      await expectSame(auto, literal, testInfo, `${table} ${JSON.stringify(host)}`);
    }
  }
});

test("a light host wins over a dark preference", async ({ page }, testInfo) => {
  for (const table of [...SWITCHING, CELLS]) {
    const literal = await shot(page, `${table}.light-literal`, { scheme: "dark", ...FOLLOWS });
    for (const host of LIGHT) {
      const auto = await shot(page, `${table}.auto`, { scheme: "dark", ...FOLLOWS, ...host });
      await expectSame(auto, literal, testInfo, `${table} ${JSON.stringify(host)}`);
    }
  }
});

test("the nearest host's theme wins", async ({ page }, testInfo) => {
  const nested: [PageParts, Scheme][] = [
    [{ html: 'data-bs-theme="dark"', around: ['<div data-bs-theme="light">', "</div>"] }, "light"],
    [{ html: 'data-bs-theme="light"', around: ['<div data-bs-theme="dark">', "</div>"] }, "dark"],
    [{ body: 'class="quarto-dark"', around: ['<div data-bs-theme="light">', "</div>"] }, "light"],
    [{ body: 'class="quarto-light"', around: ['<div data-bs-theme="dark">', "</div>"] }, "dark"],
  ];
  for (const table of SWITCHING) {
    for (const [host, scheme] of nested) {
      const auto = await shot(page, `${table}.auto`, { scheme: "light", ...host });
      const literal = await shot(page, `${table}.${scheme}-literal`, { scheme: "light", ...host });
      await expectSame(auto, literal, testInfo, `${table} ${JSON.stringify(host)}`);
    }
  }
});

test("a table with its own background colors stays light", async ({ page }, testInfo) => {
  const literal = await shot(page, "stylized.light-literal", { scheme: "dark", ...FOLLOWS });
  await expectSame(
    await shot(page, "stylized.auto", { scheme: "dark", ...FOLLOWS }),
    literal,
    testInfo,
    "preference",
  );
  await expectSame(
    await shot(page, "stylized.auto", { scheme: "dark", ...FOLLOWS, ...DARK[0]! }),
    literal,
    testInfo,
    "dark host",
  );
});

test("fixed modes ignore host and preference", async ({ page }, testInfo) => {
  for (const table of TABLES) {
    const light = await shot(page, `${table}.light`, { scheme: "dark", ...DARK[0]! });
    const lightLiteral = await shot(page, `${table}.light-literal`, { scheme: "dark", ...DARK[0]! });
    await expectSame(light, lightLiteral, testInfo, `${table} light`);
    if (BLENDED.includes(table)) {
      continue;
    }
    const dark = await shot(page, `${table}.dark`, { scheme: "light", ...LIGHT[0]! });
    const darkLiteral = await shot(page, `${table}.dark-literal`, { scheme: "light", ...LIGHT[0]! });
    await expectSame(dark, darkLiteral, testInfo, `${table} dark`);
  }
});

// The computed colors of an element (by selector) in a table fragment, as RGB channels from 0 to 255
async function colors(page: Page, name: string, scheme: Scheme, selector: string, properties: string[]) {
  await shot(page, name, { scheme, ...FOLLOWS });
  return page.locator(selector).first().evaluate((el, properties) => {
    // (An engine may serialize a mixed color as `color(srgb r g b)`, with channels from 0 to 1)
    const rgb = (s: string) => {
      const n = (s.match(/[\d.]+/g) ?? []).map(Number).slice(0, 3);
      return s.startsWith("color(srgb") ? n.map((v) => v * 255) : n;
    };
    const style = getComputedStyle(el);
    return properties.map((property) => rgb(style.getPropertyValue(property)));
  }, properties);
}

const blended = (color: number[], text: number[]) => color.map((v, i) => 0.35 * v + 0.65 * text[i]!);

function expectClose(actual: number[], expected: number[], label: string): void {
  expect(
    actual.every((v, i) => Math.abs(v - expected[i]!) <= 1),
    `${label}: ${actual} isn't ${expected.map(Math.round)}`,
  ).toBe(true);
}

test("border colors set for both modes are blended in dark", async ({ page }) => {
  // (A cell's border from `style.borders()`, black by default)
  const fig = "td:text-is('fig')";
  const [light] = await colors(page, "cells.auto", "light", fig, ["border-bottom-color"]);
  expect(light).toEqual([0, 0, 0]);
  const [dark, text] = await colors(page, "cells.auto", "dark", fig, ["border-bottom-color", "color"]);
  expectClose(dark!, blended([0, 0, 0], text!), "cell");

  // (A table's border color from `tab_options()`, here through `opt_stylize()`)
  const [literal] = await colors(page, "stylized.dark-literal", "light", ".gt_table", ["border-top-color"]);
  const [forced, tableText] = await colors(page, "stylized.dark", "light", ".gt_table", ["border-top-color", "color"]);
  expectClose(forced!, blended(literal!, tableText!), "table");
});

test("fills without contrast text get it in dark only", async ({ page }) => {
  // (The first row's `num` cell, with a white fill from `data_color(autocolor_text=False)`)
  const num = "td:text-is('0.11')";
  const [light] = await colors(page, "cells.auto", "light", num, ["color"]);
  const [table] = await colors(page, "cells.auto", "light", ".gt_table", ["color"]);
  expect(light).toEqual(table);
  const [dark] = await colors(page, "cells.auto", "dark", num, ["color"]);
  expect(dark).toEqual([51, 51, 51]);
});

test("a shadow root follows the page's color scheme only", async ({ page }) => {
  const background = async (parts: PageParts, scheme: Scheme) => {
    await page.emulateMedia({ colorScheme: scheme });
    await page.setContent(pageHtml(parts, '<div id="host"></div>'));
    await page.evaluate((html) => {
      document.getElementById("host")!.attachShadow({ mode: "open" }).innerHTML = html;
    }, fragment("plain.auto"));
    return page.locator(".gt_table").evaluate((el) => getComputedStyle(el).backgroundColor);
  };
  expect(await background(FOLLOWS, "dark")).toBe("rgb(30, 30, 30)");
  // (The host's theme isn't seen from inside it)
  expect(await background(DARK[0]!, "dark")).toBe("rgb(255, 255, 255)");
});

// The CSS that tables made with `opt_shared_css()` leave to the page, as a `<style>` element
const sharedCss = (name = "shared") => `<style>${readFileSync(join(fixtures, `${name}.css`), "utf-8")}</style>`;

test("tables that share the page's CSS are drawn as tables with their own", async ({ page }, testInfo) => {
  for (const table of [...TABLES, CELLS]) {
    for (const variant of ["auto", "light", "dark"]) {
      for (const scheme of ["light", "dark"] as const) {
        const own = await shot(page, `${table}.${variant}`, { scheme, ...FOLLOWS });
        const shared = await shot(page, `${table}.${variant}-shared`, { scheme, head: FOLLOWS.head + sharedCss() });
        await expectSame(shared, own, testInfo, `${table} ${variant} ${scheme}`);
      }
    }
  }
});

test("the shared CSS can come after the tables, and a host's theme reaches them", async ({ page }, testInfo) => {
  for (const table of SWITCHING) {
    const own = await shot(page, `${table}.auto`, { scheme: "light", ...DARK[0] });
    const shared = await shot(page, `${table}.auto-shared`, { scheme: "light", ...DARK[0], around: ["", sharedCss()] });
    await expectSame(shared, own, testInfo, table);
  }
});

test("tables take the theme of the page's shared CSS, or keep their own", async ({ page }, testInfo) => {
  // (`themed` and `navy` have a theme of their own; the others take the page's)
  for (const table of [...TABLES, "padded", CELLS]) {
    for (const scheme of ["light", "dark"] as const) {
      const own = await shot(page, `${table}.auto-themed`, { scheme, ...FOLLOWS });
      const shared = await shot(page, `${table}.auto-themed-shared`, { scheme, head: FOLLOWS.head + sharedCss("shared-themed") });
      await expectSame(shared, own, testInfo, `${table} ${scheme}`);
    }
  }
});

test("tables with different themes share the CSS on one page", async ({ page }, testInfo) => {
  const names = ["plain", "themed", "navy", "stylized"];
  for (const scheme of ["light", "dark"] as const) {
    await page.emulateMedia({ colorScheme: scheme });
    await page.setContent(pageHtml({ head: FOLLOWS.head + sharedCss() }, names.map((name) => fragment(`${name}.auto-shared`)).join("")));
    const together = new Map<string, Buffer>();
    for (const name of names) {
      together.set(name, await page.locator(`#t-${name} .gt_table`).screenshot());
    }
    for (const name of names) {
      const own = await shot(page, `${name}.auto`, { scheme, ...FOLLOWS });
      await expectSame(together.get(name)!, own, testInfo, `${name} ${scheme}`);
    }
  }
});

test("CSS added to a table wins over the shared CSS, wherever that is", async ({ page }, testInfo) => {
  // (Rules as specific as the shared ones, which come after them on the page in the second case)
  for (const scheme of ["light", "dark"] as const) {
    const own = await shot(page, "custom.auto", { scheme, ...FOLLOWS });
    const before = await shot(page, "custom.auto-shared", { scheme, head: FOLLOWS.head + sharedCss() });
    const after = await shot(page, "custom.auto-shared", { scheme, ...FOLLOWS, around: ["", sharedCss()] });
    await expectSame(before, own, testInfo, `before ${scheme}`);
    await expectSame(after, own, testInfo, `after ${scheme}`);
  }
});

test("a page's stylesheet before the shared CSS doesn't restyle the tables", async ({ page }, testInfo) => {
  // (A rule as specific as the shared ones: it loses to a table's own CSS, which comes after it)
  const host = { body: 'id="page"' };
  const rule = "<style>#page .gt_row { padding: 20px }</style>";
  const own = await shot(page, "plain.auto", { scheme: "light", ...host, head: rule });
  const shared = await shot(page, "plain.auto-shared", { scheme: "light", ...host, head: rule + sharedCss() });
  await expectSame(shared, own, testInfo, "before");
  // (After the shared CSS, it wins, as the documentation says)
  const after = await shot(page, "plain.auto-shared", { scheme: "light", ...host, head: sharedCss() + rule });
  expect(after.equals(own)).toBe(false);
});

test("interactive tables share the page's CSS, and the tables in their rows' details have their own", async ({ page }, testInfo) => {
  // (The details are in a shadow root, where the page's shared CSS doesn't reach)
  const draw = async (name: string, scheme: Scheme, head: string) => {
    await page.emulateMedia({ colorScheme: scheme });
    await page.setContent(pageHtml({ head }, fragment(name)));
    const el = page.locator("gt-table");
    await expect(el).toHaveAttribute("data-gti-state", "ready");
    await el.locator(".gt-i-expand").first().click();
    await expect(el.locator(".gt-i-details-content .gt_table")).toBeVisible();
    // (Once the details have opened)
    return el.screenshot({ animations: "disabled" });
  };
  for (const scheme of ["light", "dark"] as const) {
    const own = await draw("gti.auto", scheme, FOLLOWS.head);
    const shared = await draw("gti.auto-shared", scheme, FOLLOWS.head + sharedCss());
    await expectSame(shared, own, testInfo, scheme);
  }
});

const PAGE_VARIABLES = "<style>:root { --gt-data-row-padding: 2px; --gt-color-border: #ff0000 }</style>";

test("page CSS sets variables", async ({ page }) => {
  await shot(page, "plain.auto", { scheme: "light", head: PAGE_VARIABLES });
  const cell = page.locator("td.gt_row").first();
  expect(await cell.evaluate((el) => getComputedStyle(el).paddingTop)).toBe("2px");
  expect(await cell.evaluate((el) => getComputedStyle(el).borderTopColor)).toBe("rgb(255, 0, 0)");
});

test("Python-set values beat page CSS", async ({ page }) => {
  await shot(page, "padded.auto", { scheme: "light", head: PAGE_VARIABLES });
  const cell = page.locator("td.gt_row").first();
  expect(await cell.evaluate((el) => getComputedStyle(el).paddingTop)).toBe("6px");
});

// A docs site's link styles, as Bootstrap's are on Quarto and Great Docs pages
const LINK_STYLES =
  "<style>a { color: #18BC9C; text-decoration: none; text-underline-offset: 3px; font-weight: 400 }" +
  " a:hover { color: #13967D; text-decoration: underline wavy }</style>";

const linkStyles = (page: Page) =>
  page.locator(".gt_table a").evaluateAll((links) =>
    links.map((a) => {
      const [own, around] = [getComputedStyle(a), getComputedStyle(a.parentElement!)];
      return {
        // (Whether the link has the color and weight of the text around it)
        inherits: own.color === around.color && own.fontWeight === around.fontWeight,
        color: own.color,
        line: `${own.textDecorationLine} ${own.textDecorationStyle} ${own.textUnderlineOffset}`,
      };
    }),
  );

test("a page's link styles don't reach the table's links", async ({ page }, testInfo) => {
  // (The links: the title's, then each row's `fmt_url()`, `fmt_email()` and `fmt_markdown()` links
  // (with a color of their own, a button, and in bold, in the second row), then the source note's)
  const inherits = [true, true, true, true, false, false, true, true];
  const underlined = inherits.map((_, i) => (i === 5 ? "none solid auto" : "underline solid auto"));
  const variants: [string, string, Scheme[]][] = [
    ["auto", "", ["light", "dark"]],
    ["auto-shared", sharedCss(), ["light", "dark"]],
    // (The literal CSS is the light table's)
    ["light-literal", "", ["light"]],
  ];
  for (const [variant, css, schemes] of variants) {
    for (const scheme of schemes) {
      const label = `${variant} ${scheme}`;
      const head = FOLLOWS.head + css;
      const own = await shot(page, `links.${variant}`, { scheme, head });
      const hosted = await shot(page, `links.${variant}`, { scheme, head: head + LINK_STYLES });
      await expectSame(hosted, own, testInfo, label);

      const rest = await linkStyles(page);
      expect(rest.map((link) => link.inherits), label).toEqual(inherits);
      expect(rest.map((link) => link.line), label).toEqual(underlined);
      expect(rest[4]!.color, label).toBe("rgb(204, 0, 0)");
      expect(rest[5]!.color, label).toBe("rgb(255, 255, 255)");
      // (A hovered link looks as it does at rest)
      const links = page.locator(".gt_table a");
      for (let i = 0; i < rest.length; i++) {
        await links.nth(i).hover();
        expect((await linkStyles(page))[i], `${label} link ${i}`).toEqual(rest[i]);
      }
      await page.mouse.move(0, 0);
    }
  }
});

test("text is readable", async ({ page }) => {
  for (const table of [...TABLES, CELLS]) {
    for (const scheme of ["light", "dark"] as const) {
      await shot(page, `${table}.auto`, { scheme, ...FOLLOWS });
      expect(await lowContrast(page), `${table} ${scheme}`).toEqual([]);
    }
  }
});

test("gallery", async ({ page }, testInfo) => {
  for (const table of [...TABLES, CELLS]) {
    const pictures: Buffer[] = [];
    for (const scheme of ["light", "dark"] as const) {
      // (A table with its own background colors stays light in "auto" mode: its dark picture is the forced one)
      const picture = await shot(page, `${table}.${table === "stylized" && scheme === "dark" ? "dark" : "auto"}`, {
        scheme,
        ...FOLLOWS,
      });
      const path = testInfo.outputPath(`${table}-${scheme}.png`);
      writeFileSync(path, picture);
      await testInfo.attach(`${table}-${scheme}.png`, { path, contentType: "image/png" });
      pictures.push(picture);
    }
    expect(pictures[0]!.equals(pictures[1]!), `${table} looks the same in dark`).toBe(false);
  }
});
