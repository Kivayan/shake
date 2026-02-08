import { readFile, writeFile, mkdir } from "node:fs/promises";
import { dirname, resolve } from "node:path";

const INPUT_PATH = resolve("data/iba-cocktails-wiki.json");
const OUTPUT_PATH = resolve("src/data/cocktails.json");

const volumePattern = /(\d+(?:[.,]\d+)?)\s*(ml|cl|oz)\b/i;

const toSlug = (value) =>
  value
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/(^-|-$)/g, "");

const parseAmountMl = (raw) => {
  const match = raw.match(volumePattern);
  if (!match) {
    return null;
  }

  const amount = Number(match[1].replace(",", "."));
  if (Number.isNaN(amount)) {
    return null;
  }

  const unit = match[2].toLowerCase();
  if (unit === "ml") {
    return Number(amount.toFixed(2));
  }

  if (unit === "cl") {
    return Number((amount * 10).toFixed(2));
  }

  if (unit === "oz") {
    return Number((amount * 29.5735).toFixed(2));
  }

  return null;
};

const splitCombinedIngredient = (raw) => {
  const normalized = raw.replace(/\s+/g, " ").trim();
  const splitPoints = [...normalized.matchAll(/(?<!^)\d+(?:[.,]\d+)?\s*(?:ml|cl)\b/gi)].map(
    (match) => match.index ?? 0,
  );

  if (splitPoints.length < 2) {
    return [normalized];
  }

  const parts = [];
  let start = 0;
  for (let i = 1; i < splitPoints.length; i += 1) {
    const cut = splitPoints[i];
    parts.push(normalized.slice(start, cut).trim());
    start = cut;
  }
  parts.push(normalized.slice(start).trim());
  return parts.filter(Boolean);
};

const cleanupIngredientName = (raw) => {
  return raw
    .replace(volumePattern, "")
    .replace(/\([^)]*\)/g, "")
    .replace(/^[-:,\s]+/, "")
    .replace(/\s{2,}/g, " ")
    .trim();
};

const canonicalizeIngredientName = (name) => {
  if (/\bsugar syrup\b/i.test(name)) {
    return name.replace(/\bsugar syrup\b/gi, "simple syrup");
  }

  return name;
};

const normalizeIngredient = (rawIngredient) => {
  const raw = rawIngredient.replace(/\s+/g, " ").trim();
  const amountMl = parseAmountMl(raw);
  let name = cleanupIngredientName(raw);
  let note = null;

  if (/^top with /i.test(name)) {
    name = name.replace(/^top with\s+/i, "");
    note = "top up";
  }

  if (/ to top up$/i.test(name)) {
    name = name.replace(/\s+to top up$/i, "");
    note = "top up";
  }

  if (!name) {
    name = raw;
  }

  name = canonicalizeIngredientName(name);

  return {
    name,
    amountMl,
    note,
    raw,
  };
};

const normalizeCocktail = (cocktail) => {
  const ingredients = (cocktail.ingredients ?? [])
    .flatMap((ingredient) => splitCombinedIngredient(ingredient))
    .map(normalizeIngredient);

  return {
    id: toSlug(cocktail.name),
    name: cocktail.name,
    category: cocktail.category,
    type: cocktail.type,
    served: cocktail.served ?? null,
    glass: cocktail.standard_drinkware ?? null,
    method: cocktail.method,
    notes: cocktail.notes ?? null,
    image: {
      src: null,
      alt: `${cocktail.name} cocktail`,
    },
    ingredients,
  };
};

const main = async () => {
  const raw = await readFile(INPUT_PATH, "utf8");
  const parsed = JSON.parse(raw);
  const normalized = parsed.map(normalizeCocktail);

  await mkdir(dirname(OUTPUT_PATH), { recursive: true });
  await writeFile(OUTPUT_PATH, `${JSON.stringify(normalized, null, 2)}\n`, "utf8");

  console.log(`Normalized ${normalized.length} cocktails to ${OUTPUT_PATH}`);
};

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
