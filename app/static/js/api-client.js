// api-client.js: the only module that calls fetch(). One function per endpoint.
const API_ROOT = "/api";

export class ApiError extends Error {
  constructor(status, detail) {
    super(detail);
    this.name = "ApiError";
    this.status = status;
  }
}

// The text the server gave for an error: {"detail": "..."} for the errors of the
// service, a list of {"msg": ...} when FastAPI itself rejects a parameter (422).
async function errorDetail(response) {
  try {
    const body = await response.json();
    if (typeof body.detail === "string") {
      return body.detail;
    }
    if (Array.isArray(body.detail)) {
      return body.detail.map((item) => item.msg).join("; ");
    }
  } catch {
    // the body is not JSON: use the status text below
  }
  return response.statusText || `HTTP ${response.status}`;
}

// fetch() does NOT fail on 404 or 422: it only fails when there is no answer at all,
// so the status must be checked here.
async function getJson(path, params = new URLSearchParams(), signal) {
  const query = params.toString();
  const url = query ? `${API_ROOT}${path}?${query}` : `${API_ROOT}${path}`;
  const response = await fetch(url, {
    headers: { Accept: "application/json" },
    signal,
  });
  if (!response.ok) {
    throw new ApiError(response.status, await errorDetail(response));
  }
  return response.json();
}

export function fetchIndicators(signal) {
  return getJson("/indicators", undefined, signal);
}

export function fetchRegions(signal) {
  return getJson("/regions", undefined, signal);
}

// region = "" means all the countries.
export function fetchCountries(region, signal) {
  const params = new URLSearchParams();
  if (region) {
    params.set("region", region);
  }
  return getJson("/countries", params, signal);
}

export function fetchPeriodAverages(query, signal) {
  const params = new URLSearchParams({
    first_year: String(query.firstYear),
    last_year: String(query.lastYear),
    period_years: String(query.periodYears),
  });
  for (const iso3 of query.countryIso3s) {
    params.append("country", iso3); // the parameter is repeated: country=ROU&country=FRA
  }
  // Indicator codes such as NY.GDP.PCAP.CD come from the data: protect the path.
  const code = encodeURIComponent(query.indicatorCode);
  return getJson(`/indicators/${code}/period-averages`, params, signal);
}
