// period-averages-model.js: defaults, selection rules and reshaping of the JSON.
// No DOM and no fetch here, so these functions can be tested on their own.

export const PERIOD_LENGTHS = [1, 2, 5, 10];
const DEFAULT_PERIOD_YEARS = 5;
const DEFAULT_INDICATOR_CODE = "SH.XPD.CHEX.GD.ZS";
const DEFAULT_REGION = "Europe & Central Asia";
const DEFAULT_COUNTRY_COUNT = 5;
const PREFERRED_COUNTRIES = ["ROU", "FRA", "DEU", "ITA", "ESP"];

// The values the server put in data-* attributes of the page.
export function readDefaults(dataset) {
  return {
    firstYear: Number(dataset.firstYear),
    lastYear: Number(dataset.lastYear),
    maxCountries: Number(dataset.maxCountries),
    periodYears: DEFAULT_PERIOD_YEARS,
  };
}

export function pickDefaultIndicator(indicators) {
  const wanted = indicators.find((indicator) => indicator.code === DEFAULT_INDICATOR_CODE);
  return (wanted ?? indicators[0])?.code ?? "";
}

export function pickDefaultRegion(regions) {
  return regions.includes(DEFAULT_REGION) ? DEFAULT_REGION : (regions[0] ?? "");
}

// A few well-known countries first (when they are in the list), then the first ones.
export function defaultCountries(countries, maxCountries) {
  const count = Math.min(DEFAULT_COUNTRY_COUNT, maxCountries);
  const available = countries.map((country) => country.iso3);
  const preferred = PREFERRED_COUNTRIES.filter((iso3) => available.includes(iso3));
  const others = available.filter((iso3) => !preferred.includes(iso3));
  return [...preferred, ...others].slice(0, count);
}

// Each selected country keeps its colour while it stays selected, so ticking another
// country never repaints the lines that are already on the chart.
export class ColorSlots {
  constructor(size) {
    this.size = size;
    this.slots = new Map();
  }

  update(selectedIso3s) {
    for (const iso3 of [...this.slots.keys()]) {
      if (!selectedIso3s.includes(iso3)) {
        this.slots.delete(iso3);
      }
    }
    const used = new Set(this.slots.values());
    for (const iso3 of selectedIso3s) {
      if (this.slots.has(iso3)) {
        continue;
      }
      let slot = 0;
      while (used.has(slot)) {
        slot += 1;
      }
      this.slots.set(iso3, slot % this.size);
      used.add(slot);
    }
  }

  slotOf(iso3) {
    return this.slots.get(iso3) ?? 0;
  }
}

export function axisTitle(indicator) {
  return indicator.unit ? `${indicator.name} (${indicator.unit})` : indicator.name;
}

// {columns, rows}: a row has the country name and one value per period (null = no data).
export function toTable(report) {
  return {
    columns: ["Country", ...report.periods.map((period) => period.label)],
    rows: report.series.map((series) => ({
      name: series.country_name,
      cells: series.averages,
    })),
  };
}

// {labels, yTitle, lines}: what the chart needs. The periods are the x axis.
export function toChart(report, colorSlots) {
  return {
    labels: report.periods.map((period) => period.label),
    yTitle: axisTitle(report.indicator),
    lines: report.series.map((series) => ({
      label: series.country_name,
      values: series.averages,
      colorSlot: colorSlots.slotOf(series.country_iso3),
    })),
  };
}

// Selected countries that have no value at all are not in the report.
export function countriesWithoutData(selectedIso3s, report) {
  const shown = new Set(report.series.map((series) => series.country_iso3));
  return selectedIso3s.filter((iso3) => !shown.has(iso3));
}
