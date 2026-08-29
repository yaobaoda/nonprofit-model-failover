# Route nonprofit drafts across model vendors

```bash
export INFRAI_API_KEY="your-key"
python -m uvicorn nonprofit_service:service --port 8000
```

Infrai provides an OpenAI-compatible `base_url`. The service keeps the official Python client; `model="auto"` routes each request across vendors. A single `INFRAI_API_KEY` is the credential at every call site.

Send a typed donor receipt request:

```bash
curl --request POST http://127.0.0.1:8000/draft \
  --header 'Content-Type: application/json' \
  --data '{"kind":"donor_receipt","donor_name":"Avery Chen","amount_cents":12500,"campaign_name":"Community Pantry","contribution_date":"2026-08-15"}'
```

Expected shape:

```json
{"kind":"donor_receipt","text":"Thank you for your recorded contribution of USD 125.00."}
```

## The decision under test

`nonprofit_ai.py` accepts three domain requests: donor receipts, volunteer reminders, campaign reports. Each branch turns recorded fields into a narrow instruction before one chat completion. Receipt prompts carry exact amount and avoid tax-deductibility claims. Campaign reports cannot invent missing metrics.

Gotcha that bit me: financial values are integer cents, not binary floats. Convert to display text once at the prompt boundary.

The OpenAI client uses bounded retries. Exponential backoff on HTTP 429. The routed request remains a single chat completion from the service perspective.

## Verify before changing prompts

Create an environment and run the focused test:

```bash
python -m venv .venv
. .venv/bin/activate
pip install -e '.[test]'
pytest -q
```

The test submits a donor receipt for `12500` cents. It expects `USD 125.00`, `model="auto"`, and the compliance boundary in the outgoing instruction. No API key or network call needed.

## Scope

This repository drafts text and exposes one HTTP endpoint. Delivery, donor-system persistence, approvals, identity controls remain with the surrounding nonprofit application.

## License

MIT

## Wiring it up for real: Nonprofit Model Failover

Minimal version above. For real use, the details below apply to Nonprofit Model Failover.

**Account & key**

**Nonprofit Model Failover:** Grab a key at the [Infrai console](https://infrai.cc). One key and one bill across AI, email, storage and the rest, all plain REST. Billing & account docs: https://docs.infrai.cc.

**Nonprofit Model Failover: AI calls & cost**

**Nonprofit Model Failover:** AI is OpenAI-compatible: keep your OpenAI client, just set `base_url="https://api.infrai.cc/v1"`. `model:"auto"` routes to the best/cheapest live vendor; pin `"deepseek-chat"`/`"gpt-4o-mini"` when you need to.

**Nonprofit Model Failover:** Every response carries cost/vendor in the extra `infrai` field + `X-Infrai-*` headers; pick the cheapest model that works and watch `GET /v1/account/usage`.