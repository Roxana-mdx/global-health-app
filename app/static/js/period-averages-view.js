// period-averages-view.js: draws the drop-downs, the table and the chart. It decides nothing.
// Every text from the API is set with textContent (never innerHTML), so a country name
// can never inject markup or scripts into the page.

const MISSING = "—"; // em dash: no value for this period
const numberFormat = new Intl.NumberFormat("en-US", {
  minimumFractionDigits: 2,
  maximumFractionDigits: 2,
});

function fillSelect(select, options, selectedValue) {
  const items = options.map(({ value, label }) => {
    const item = document.createElement("option");
    item.value = value;
    item.textContent = label;
    return item;
  });
  select.replaceChildren(...items);
  select.value = selectedValue;
}

export class PeriodAveragesView {
  constructor(root = document) {
    this.indicatorSelect = root.getElementById("indicator");
    this.regionSelect = root.getElementById("region");
    this.periodSelect = root.getElementById("period-years");
    this.countrySummary = root.getElementById("country-summary");
    this.countryList = root.getElementById("country-list");
    this.status = root.getElementById("status");
    this.canvas = root.getElementById("averages-chart");
    this.table = root.getElementById("averages-table");
    this.chart = null;
  }

  fillIndicators(indicators, selectedCode) {
    fillSelect(
      this.indicatorSelect,
      indicators.map((i) => ({ value: i.code, label: `${i.name} (${i.code})` })),
      selectedCode,
    );
  }

  fillRegions(regions, selectedRegion) {
    const options = [{ value: "", label: "All regions" }];
    for (const region of regions) {
      options.push({ value: region, label: region });
    }
    fillSelect(this.regionSelect, options, selectedRegion);
  }

  fillPeriodLengths(lengths, selectedLength) {
    fillSelect(
      this.periodSelect,
      lengths.map((n) => ({ value: String(n), label: n === 1 ? "1 year" : `${n} years` })),
      String(selectedLength),
    );
  }

  // One check box per country. When the maximum is reached, the unchecked ones are disabled.
  renderCountries(countries, selectedIso3s, maxCountries) {
    const full = selectedIso3s.length >= maxCountries;
    const items = countries.map((country) => {
      const checkbox = document.createElement("input");
      checkbox.type = "checkbox";
      checkbox.value = country.iso3;
      checkbox.checked = selectedIso3s.includes(country.iso3);
      checkbox.disabled = full && !checkbox.checked;
      const label = document.createElement("label");
      label.append(checkbox, country.name);
      const item = document.createElement("li");
      item.append(label);
      return item;
    });
    this.countryList.replaceChildren(...items);
    this.countrySummary.textContent = selectedIso3s.length
      ? `${selectedIso3s.length} of at most ${maxCountries} countries chosen`
      : "Choose countries";
  }

  // The view only reports what the user did; the controller decides what happens.
  bind(handlers) {
    this.indicatorSelect.addEventListener("change", () =>
      handlers.onIndicatorChange(this.indicatorSelect.value));
    this.regionSelect.addEventListener("change", () =>
      handlers.onRegionChange(this.regionSelect.value));
    this.periodSelect.addEventListener("change", () =>
      handlers.onPeriodYearsChange(Number(this.periodSelect.value)));
    this.countryList.addEventListener("change", (event) => {
      if (event.target.matches("input[type=checkbox]")) {
        handlers.onCountryToggle(event.target.value, event.target.checked);
      }
    });
  }

  showStatus(text, { isError = false } = {}) {
    this.status.textContent = text;
    this.status.classList.toggle("error", isError);
  }

  clearResults() {
    this.table.replaceChildren();
    this.chart?.destroy();
    this.chart = null;
  }

  renderTable(table) {
    const head = document.createElement("tr");
    table.columns.forEach((column, index) => {
      const cell = document.createElement("th");
      cell.scope = "col";
      cell.textContent = column;
      if (index > 0) {
        cell.className = "number";
      }
      head.append(cell);
    });
    const thead = document.createElement("thead");
    thead.append(head);

    const tbody = document.createElement("tbody");
    for (const row of table.rows) {
      const tableRow = document.createElement("tr");
      const name = document.createElement("th");
      name.scope = "row";
      name.textContent = row.name;
      tableRow.append(name);
      for (const value of row.cells) {
        const cell = document.createElement("td");
        cell.className = "number";
        cell.textContent = value === null ? MISSING : numberFormat.format(value);
        tableRow.append(cell);
      }
      tbody.append(tableRow);
    }
    this.table.replaceChildren(thead, tbody);
  }

  renderChart(chart) {
    if (typeof Chart === "undefined") {
      throw new Error("Chart.js could not be loaded");
    }
    this.chart?.destroy();
    const styles = getComputedStyle(document.documentElement);
    const colorOf = (slot) => styles.getPropertyValue(`--series-${slot + 1}`).trim();
    Chart.defaults.color = getComputedStyle(document.body).color;

    this.chart = new Chart(this.canvas, {
      type: "line",
      data: {
        labels: chart.labels,
        datasets: chart.lines.map((line) => ({
          label: line.label,
          data: line.values,
          borderColor: colorOf(line.colorSlot),
          backgroundColor: colorOf(line.colorSlot),
          spanGaps: false, // a period without data is a gap, not an invented value
          tension: 0,
          pointRadius: 3,
        })),
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        animation: false,
        plugins: { legend: { position: "bottom" } },
        scales: {
          x: { title: { display: true, text: "Period" } },
          y: { title: { display: true, text: chart.yTitle } },
        },
      },
    });
  }
}
