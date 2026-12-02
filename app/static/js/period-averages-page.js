// period-averages-page.js: the controller. It reacts to the filters, cancels outdated
// requests and connects the other modules. Only api-client.js talks to the network.
import {
  fetchCountries,
  fetchIndicators,
  fetchPeriodAverages,
  fetchRegions,
} from "./api-client.js";
import {
  ColorSlots,
  PERIOD_LENGTHS,
  countriesWithoutData,
  defaultCountries,
  pickDefaultIndicator,
  pickDefaultRegion,
  readDefaults,
  toChart,
  toTable,
} from "./period-averages-model.js";
import { PeriodAveragesView } from "./period-averages-view.js";

class PeriodAveragesPage {
  constructor(view, defaults) {
    this.view = view;
    this.defaults = defaults;
    this.colorSlots = new ColorSlots(defaults.maxCountries);
    this.indicatorCode = "";
    this.region = "";
    this.periodYears = defaults.periodYears;
    this.countries = [];
    this.selectedIso3s = [];
    this.report = null;
    this.pendingRequest = null;
    this.pendingCountries = null;
  }

  // Loads the lists in parallel, then the countries of the default region, then draws.
  async start() {
    this.view.showStatus("Loading…");
    try {
      const [indicators, regions] = await Promise.all([fetchIndicators(), fetchRegions()]);
      this.indicatorCode = pickDefaultIndicator(indicators);
      this.region = pickDefaultRegion(regions);
      this.view.fillIndicators(indicators, this.indicatorCode);
      this.view.fillRegions(regions, this.region);
      this.view.fillPeriodLengths(PERIOD_LENGTHS, this.periodYears);
      await this.loadCountries();
    } catch (error) {
      this.view.showStatus(`Could not load the page: ${error.message}`, { isError: true });
      return;
    }
    this.view.bind({
      onIndicatorChange: (code) => {
        this.indicatorCode = code;
        return this.refresh();
      },
      onRegionChange: async (region) => {
        this.region = region;
        try {
          await this.loadCountries();
        } catch (error) {
          if (error.name !== "AbortError") {
            this.view.showStatus(`Could not load the countries: ${error.message}`, { isError: true });
          }
          return;
        }
        await this.refresh();
      },
      onPeriodYearsChange: (periodYears) => {
        this.periodYears = periodYears;
        return this.refresh();
      },
      onCountryToggle: (iso3, checked) => {
        this.toggleCountry(iso3, checked);
        return this.refresh();
      },
    });
    await this.refresh();
  }

  // The countries of the chosen region, with a default selection.
  async loadCountries() {
    this.pendingCountries?.abort();
    const request = new AbortController();
    this.pendingCountries = request;
    this.countries = await fetchCountries(this.region, request.signal);
    this.selectedIso3s = defaultCountries(this.countries, this.defaults.maxCountries);
    this.view.renderCountries(this.countries, this.selectedIso3s, this.defaults.maxCountries);
  }

  toggleCountry(iso3, checked) {
    if (checked && !this.selectedIso3s.includes(iso3)
        && this.selectedIso3s.length < this.defaults.maxCountries) {
      this.selectedIso3s = [...this.selectedIso3s, iso3];
    } else if (!checked) {
      this.selectedIso3s = this.selectedIso3s.filter((selected) => selected !== iso3);
    }
    this.view.renderCountries(this.countries, this.selectedIso3s, this.defaults.maxCountries);
  }

  currentQuery() {
    return {
      indicatorCode: this.indicatorCode,
      countryIso3s: this.selectedIso3s,
      firstYear: this.defaults.firstYear,
      lastYear: this.defaults.lastYear,
      periodYears: this.periodYears,
    };
  }

  async refresh() {
    // Only the answer to the latest filters may be drawn.
    this.pendingRequest?.abort();
    if (this.selectedIso3s.length === 0) {
      this.view.clearResults();
      this.view.showStatus("Choose at least one country.");
      return;
    }
    const request = new AbortController();
    this.pendingRequest = request;
    this.view.showStatus("Loading…");
    try {
      this.report = await fetchPeriodAverages(this.currentQuery(), request.signal);
    } catch (error) {
      if (error.name !== "AbortError") {
        this.view.clearResults();
        this.view.showStatus(`Could not load the data: ${error.message}`, { isError: true });
      }
      return;
    }
    this.colorSlots.update(this.selectedIso3s);
    this.renderReport();
  }

  renderReport() {
    this.view.renderTable(toTable(this.report));
    try {
      this.view.renderChart(toChart(this.report, this.colorSlots));
    } catch (error) {
      this.view.showStatus(`The table is shown, but the chart could not be drawn: ${error.message}`,
        { isError: true });
      return;
    }
    const missing = countriesWithoutData(this.selectedIso3s, this.report)
      .map((iso3) => this.countries.find((country) => country.iso3 === iso3)?.name ?? iso3);
    this.view.showStatus(
      missing.length ? `No values for: ${missing.join(", ")}.` : `Updated: ${this.report.series.length} countries.`,
    );
  }
}

const root = document.getElementById("period-averages-page");
new PeriodAveragesPage(new PeriodAveragesView(), readDefaults(root.dataset)).start();
