# Lab 4 results

Client-side rendering and a REST API. The application now has a documented JSON API (`/api/docs`) and a second page, `/period-averages`, which is built in the browser.

## Task 4.1: requests to the REST API

The requests were made in the interactive documentation at `http://127.0.0.1:8000/api/docs` (*Try it out*, then *Execute*), except where a section says otherwise.

### The lookup lists

`GET /api/countries?region=Europe & Central Asia` returns the countries of one region as `{"iso3", "name"}`. The same group has `GET /api/regions` and `GET /api/indicators`; the pages use them to fill their drop-down lists.

![Countries of a region](img/lab4_api_countries.png)

### 200 OK: the average of an indicator per period

The main endpoint is `GET /api/indicators/{indicator_code}/period-averages`.

Request: `GET /api/indicators/SH.XPD.CHEX.GD.ZS/period-averages?country=ROU&country=FRA&first_year=1990&last_year=2023&period_years=5`

![200 response](img/lab4_api_200.png)

![The rest of the 200 response](img/lab4_api_200_series.png)

The server answers with status 200 and a JSON body with three parts: the `indicator` (code, name, unit), the list of `periods` (`1990–1994`, `1995–1999`, ...) and one `series` per country, with one average per period in the same order. The `country` parameter is repeated for each country.

France and Romania have `null` for the first two periods (no health expenditure data before 2000), then one average per period, for example `9.96` and `4.8` for 2000–2004. The numbers are JSON numbers (`4.8`), not strings; the page shows them with two decimals (`4.80`).

### 404 Not Found: an unknown indicator

Request: the same, with the indicator code `NOPE`.

![404 response](img/lab4_api_404.png)

The answer is `404` and `{"detail": "unknown indicator 'NOPE'"}`. The service raises `UnknownIndicatorError`, which knows nothing about HTTP; the controller turns it into the status code 404. The resource named in the path (the indicator) does not exist.

### 422 Unprocessable Content from the service: values that make no sense

Request: `first_year=2010` and `last_year=2009`.

![422 from the service](img/lab4_api_422.png)

The answer is `422` and `{"detail": "first_year 2010 is after last_year 2009"}`. The request is well formed, but the values are not valid. This error comes from the service (`InvalidQueryError`), and the controller maps it to 422.

### 422 from FastAPI: a malformed parameter

Request: `...?period_years=0`, opened directly in the browser address bar.

![422 from FastAPI](img/lab4_api_422_validation.png)

The answer is `422` and the body is a list of errors: `"loc": ["query", "period_years"]` says the error is in the query parameter `period_years`, and `"msg"` says that the value must be greater than or equal to 1. The service was never called: FastAPI rejected the value first.

There are therefore two sources of 422 with two body shapes: the rules of the service give `{"detail": "text"}`, while FastAPI rejects malformed values (a text where a year is expected, `period_years` below 1) before the service is called, with a list of errors.

The interactive page also knows the rule. It reads `minimum: 1` for `period_years` from the OpenAPI description, so it refuses to send `0` at all and shows a message in the browser:

![Swagger UI blocks the request](img/lab4_server.png)

The OpenAPI description documents only the list-shaped 422 of FastAPI:

![How OpenAPI documents the 422](img/lab4_api_openapi_422.png)

The 422 of the service (a plain text in `detail`) and the 404 are not declared in the route, so the interactive page marks the 404 as "Undocumented".

## Task 4.2: the client-side rendered page and the comparison

### The page

`http://127.0.0.1:8000/period-averages` shows the health expenditure (% of GDP) of five countries in 5-year periods, as a chart and as a table. The first two periods (1990–1994, 1995–1999) have no values: the health expenditure series start in 2000, so the table shows "—" and the chart leaves a gap instead of inventing a value.

![Chart and table](img/lab4_page_chart.png)

### The requests in the developer tools (F12, Network)

When the page opens, the server sends only the shell, an almost empty HTML page (`period-averages`, type *document*, 3.5 kB):

![The shell](img/lab4_period_averages_network_doc.png)

Everything else is requested by the JavaScript with `fetch()` (filter *Fetch/XHR*):

| Request | Size |
|---|---|
| `indicators` | 1.2 kB |
| `regions` | 0.3 kB |
| `countries?region=Europe+%26+Central+Asia` | 2.1 kB |
| `period-averages?first_year=...` (first chart, 5-year periods) | 1.1 kB |
| `period-averages?first_year=...` (after changing the period length to 10 years) | 0.9 kB |

![The fetch requests](img/lab4_network_fetch_xhr.png)

After the period length was changed, only **one new request** appeared (the last row): the page did not reload, and only the table and the chart changed. All the requests were started by `api-client.js`, the only module that calls `fetch()`.

### Comparison with the server-side page of lab 3

The observations page of lab 3 (`/`) is one *document* request of 43.8 kB: the server builds the whole HTML page, with the filter form and the table of 50 rows.

![Lab 3 page](img/lab4_observations_network_doc.png)

| | Server-side rendering (lab 3) | Client-side rendering (lab 4) |
|---|---|---|
| Where the HTML is built | on the server, with Jinja2 templates | in the browser, with JavaScript |
| What the server sends first | the complete page (43.8 kB here) | a shell (3.5 kB) |
| Changing a filter | a new request and a new complete page | one `fetch()` of about 1 kB of JSON; only the table and the chart change |
| Without JavaScript | works | shows the empty shell (a message asks for JavaScript) |
| Other clients | need their own endpoints | use the same REST API |
| Code | one language (Python) | two languages and a contract, the API, between them |

The sizes come from two different pages (a table of 50 rows against a chart of five series), so they show the order of magnitude, not an exact comparison. The main difference is what crosses the network after each change of a filter: a full HTML page in lab 3, a small JSON in lab 4.

## Task 4.4: why DTOs and not the domain types


1. The DTOs define the public contract: clients depend on the field names, so renaming a field in a domain type or a column in the database must not silently change what they receive.
2. They control the representation: the averages are `Decimal` in Python, which would be sent as a string (`"71.01"`); `_to_number()` sends a JSON number, so the chart can use it as it is.
3. They expose only what is needed: internal fields, such as database ids and the number of observations per period, stay on the server.