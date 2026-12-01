import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";

const src = readFileSync(new URL("./ui/ThemeProvider.tsx", import.meta.url), "utf8");

test("themeId effects never write localStorage", () => {
  const effects = [...src.matchAll(/useEffect\(\(\) => \{(.*?)\}, \[[^\]]*\]\);/gs)].map((m) => m[1]);
  assert.ok(effects.length >= 2);
  for (const body of effects) assert.doesNotMatch(body, /setItem/);
});

test("the setter persists the chosen id", () => {
  assert.match(src, /setThemeIdState\(id\);[\s\S]*?setItem\(THEME_STORAGE_KEY, id\)/);
});
