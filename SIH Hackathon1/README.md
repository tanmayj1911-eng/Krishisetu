# KrishiSetu — SIH 26033 prototype

KrishiSetu is a full-stack prototype for SIH problem statement 26033: reducing intermediary layers between farmers/FPOs and consumers or bulk buyers. It is intentionally dependency-free so a hackathon team can run and demo it on a new machine with Python installed.

## What is included

- Direct farm marketplace with search, category filters, farmer verification, farmer/FPO listings, and crop-photo upload.
- SQLite database for products, historical price points, logistics hubs, and orders (`data/krishi_setu.db`, automatically created).
- English, Hindi, and Marathi UI switching; the translation dictionary is easy to extend in `static/app.js`.
- UPAg provider adapter with honest source attribution. It supports a bootstrap official-data snapshot while you await API access, then switches to a live UPAg feed with environment configuration.
- Price-trend chart comparing direct farmer price and typical retail price, including buyer savings.
- OpenStreetMap tiles via Leaflet and OSM-based OSRM Trip API for multi-stop delivery optimisation. If that public routing service is unavailable, the server produces a transparent local-distance fallback.
- Payment-mode checkout (UPI, card, and cash-on-delivery) plus safe server-side order creation. It deliberately does **not** claim to take real money until a payment gateway is configured.
- Fulfilment API that proposes clustered deliveries, an appropriate vehicle, and estimated empty-kilometre savings.
- **Hybrid assistant.** Anything touching live platform data (prices, forecasts, orders, payments, settlement, disputes, account) is answered by the built-in rule engine straight from the database. Every other agriculture or KrishiSetu question goes to Gemini, grounded with the platform's own facts. Questions are never rejected for missing the keyword list.
- Assistant understands English, Hinglish (romanised Hindi) and Devanagari Hindi, and replies in the same language and script.
- Voice: microphone input (Web Speech API) and spoken replies (SpeechSynthesis), with per-reply Listen buttons and a read-aloud toggle.
- Role-aware farmer/buyer dashboard with listing, inventory, order and spending summaries.
- Quality grading (A/B/C) from four visible parameters, with a clear split between a **farmer-declared** grade and an **FPO-verified** grade. No government or laboratory certification is claimed anywhere.
- Quality dispute flow: the buyer either confirms the produce matches the listing or raises a dispute, which moves the order to *Under review* and holds settlement until it is resolved.
- Prototype escrow-style payment lifecycle (payment pending → confirmed → funds held → delivery → quality confirmation → funds released → settlement complete) with **T+1** settlement scheduling. No money moves: there is no gateway connected and every state is labelled as simulated.
- Trust ratings for buyers and FPOs across on-time payment, order completion, cancellations and an overall score.
- Crop-adapted 5-step post-harvest checklist, surfaced on the listing form and through the existing assistant.
- Low-connectivity support: offline listing drafts saved on the device and synced when the network returns, a Low Data Mode that skips images/map tiles and compresses photos harder, and voice input for the assistant with a graceful fallback.
- Directional forecast presentation (trend, expected price range, demand level, confidence) with named data provenance (AGMARKNET, e-NAM, state mandi portals, UPAg, AgriStack) and an explicit *prototype data* label.

## Run it

This project uses only the Python standard library (Python 3.10+).

```powershell
cd "C:\Users\hp\Documents\Codex\2026-08-29\i-am-participating-in-sih-hackathon\outputs\krishi-setu"
python app.py
```

On Windows, `py app.py` is equivalent if you use the Python launcher. Then visit [http://127.0.0.1:8000](http://127.0.0.1:8000). Use `Ctrl+C` in the terminal to stop it.

## API surface

| Method | Route | Purpose |
| --- | --- | --- |
| `GET` | `/api/products?category=&q=` | Browse marketplace listings |
| `POST` | `/api/products` | Create a crop listing (accepts base64 `image_data`) |
| `GET` | `/api/price-trends?crop=Tomato` | Direct vs retail price series |
| `GET` | `/api/upag/market-data?crop=Tomato` | UPAg adapter response and provenance |
| `GET` | `/api/upag/status` | Confirms whether official live access is configured |
| `GET` | `/api/logistics/hubs` | Collection / consolidation hubs |
| `GET` | `/api/dashboard?name=&role=` | Role-aware farmer/buyer activity dashboard |
| `POST` | `/api/routes/optimise` | OSM-based multi-stop route optimisation |
| `POST` | `/api/fulfilment/plan` | Route plus cluster/vehicle efficiency plan |
| `POST` | `/api/orders` | Creates an order and payment hand-off state |
| `GET` | `/api/chat/status` | Assistant health: whether Gemini is configured, which model, last error |
| `GET` | `/api/quality/reference` | Grade definitions, visible parameters, source labels |
| `GET` | `/api/quality/checklist?crop=&category=` | Crop-adapted post-harvest checklist |
| `GET` | `/api/quality/pending?farmer=` | Lots another FPO account can verify |
| `GET` | `/api/quality/disputes?seller=` | Open quality disputes for a seller |
| `POST` | `/api/quality/verify` | FPO records an inspected grade on a lot |
| `POST` | `/api/products/{id}/post-harvest` | Save post-harvest checklist state |
| `GET` | `/api/orders/{order_code}` | Order detail, payment timeline and dispute |
| `POST` | `/api/orders/{order_code}/payment` | Advance one step of the payment lifecycle |
| `POST` | `/api/orders/{order_code}/dispute` | Raise a quality dispute |
| `GET` | `/api/ratings?subject_type=&subject_name=` | Trust rating summary |
| `POST` | `/api/ratings` | Submit a trust rating |
| `POST` | `/api/listings/sync` | Publish offline drafts (idempotent per draft id) |
| `GET` | `/api/settlement/policy` | The T+1 settlement rule |
| `GET` | `/api/data-sources` | Data provenance and planned government integrations |

Example route request:

```json
{
  "stops": [
    {"name":"Nashik Harvest Hub","lat":19.9975,"lng":73.7898},
    {"name":"Pune Fresh Centre","lat":18.5204,"lng":73.8567},
    {"name":"Neighbourhood drops","lat":18.5624,"lng":73.9167}
  ],
  "units": 190,
  "cold_chain": true
}
```

## Connect the real UPAg feed

The UPAg portal identifies itself as the Department of Agriculture & Farmers Welfare's central data platform, with market intelligence including price, arrivals, production, trade and procurement. Its portal advertises an Open API connection but does not document a public anonymous market endpoint. Until you provide your approved API URL/key, the app labels its local values as an **official-data bootstrap snapshot** and provides the [UPAg portal source](https://upag.gov.in/).

When you receive the integration details, set these server-side (never in browser JavaScript):

```powershell
$env:UPAG_API_URL = "https://<approved-upag-endpoint>"
$env:UPAG_API_KEY = "<secret>"
python app.py
```

The normaliser in `upag_service.py` accepts a common response shape such as `data[0].modal_price`, `price`, or `value`. Send the API details and this can be tightened to UPAg's exact schema, filters, auth headers, rate limits, and refresh cadence.

## The assistant (hybrid design)

```
question -> language detection (English / Hinglish / Devanagari)
         -> router
              live data or platform action?  -> rule engine  -> database
              anything else                  -> Gemini       -> grounded with
                                                                platform facts,
                                                                the matching curated
                                                                answer, and real
                                                                price/forecast rows
              Gemini unavailable?            -> curated answer, then a plain apology
```

Rules answer: prices, forecasts, buying, account, payments, settlement, disputes, greetings.
Gemini answers: soil, fertiliser, irrigation, pests, seeds, storage, grading concepts, FPO
explanations, logistics as a concept, and any other agriculture question with no keyword match.

Live-data phrasing beats definition phrasing, so "what is the tomato price today" comes from
the database while "FPO kya hota hai?" goes to the model.

### Configuring Gemini

Put a key in `.env` (copy `.env.example`):

```
GEMINI_API_KEY=AIza...
```

Keys come from aistudio.google.com/apikey and **start with `AIza`**. A credential beginning
`AQ.` or `ya29.` is an OAuth token and will not authenticate. Leave `GEMINI_MODEL` blank to let
the app pick a working model automatically; `gemini-3.7-flash` is not a real model name.

Check it works:

```
python gemini_service.py          # prints WORKING / NOT WORKING and the exact error
```

or open `/api/chat/status` in a browser. Without a key the assistant still runs entirely on the
rule engine — no crash, no install, no network.

## What is real and what is a prototype

Being precise about this matters more than looking finished, and judges tend to ask.

| Area | Status |
| --- | --- |
| Marketplace, listings, orders, dashboards, auth (password + OTP) | Working, backed by SQLite |
| Grading, disputes, ratings, settlement scheduling | Working, persisted, with server-side authorisation |
| Route sequencing | Real nearest-neighbour logic; Google Maps supplies the road-snapped path when a key is set |
| **Escrow / funds held** | **Simulated.** No payment gateway is connected. The states model where money *would* sit; nothing is held, moved or released |
| **Settlement payout** | **Simulated.** T+1 dates are computed and displayed; no transfer happens |
| **FPO verification** | A real second-account check, but a producer-collective inspection — *not* a government or laboratory certification |
| **Market data** | Bundled historical dataset, labelled "Prototype data / historical market dataset". AGMARKNET / e-NAM / UPAg / AgriStack are named as planned integrations, not live feeds |
| **Forecasts** | Real statistics over that bundled data, presented as a direction and a range, never as a guaranteed price |
| Offline drafts | Real: stored in browser localStorage, synced idempotently by draft id |
| Voice input | Real where the browser supports Web Speech; falls back to a message otherwise |
| **Assistant answers from Gemini** | Real model output, but not verified fact-by-fact. Live prices/orders/payments never come from it |
| Session security | The client sends its user object; the server re-resolves the account and takes the **role from the database**, so a client cannot claim a role it does not have. Replace with signed sessions before production |

## Before production / final SIH demo

1. Replace the Unsplash demo images and bootstrap market data with approved UPAg records, retaining source and update timestamps.
2. Extend the role-aware dashboard into production-grade farmer, buyer, driver, FPO, and admin workflows with server-side sessions/authorization.
3. Connect a payment provider such as Razorpay **on the server**, create orders there, and verify signed webhooks before marking any payment paid.
4. Use a paid/self-hosted routing service or comply with the public OSRM and OpenStreetMap tile usage policies at scale.
5. Move SQLite to PostgreSQL; store crop photos in object storage and store only image URLs in the database.

## Technical choices for judges

- A direct list-to-buy workflow exposes the price gap and shows explicit consumer savings.
- Demand and fulfilment signals can consolidate nearby drop-offs, avoid empty kilometres, choose vehicles, and flag cold-chain needs.
- The UPAg adapter makes national market intelligence usable beside local supply instead of treating it as a disconnected dashboard.
- API boundaries are intentionally isolated: database, UPAg, payments, routing, and UI can each evolve independently as partner APIs become available.
