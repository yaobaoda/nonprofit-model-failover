# Route nonprofit drafts across model vendors

```bash
export INFRAI_API_KEY="your-key"
python -m uvicorn nonprofit_service:service --port 8000
```

Infrai exposes an OpenAI-compatible`base_url`. Keep the official Python client;`model="auto"`fans requests out to vendors. A single`INFRAI_API_KEY`authenticates every call.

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

`nonprofit_ai.py` handles three request types: donor receipts, volunteer reminders, campaign reports. Each builds a tight instruction, then fires one chat completion. Receipt prompts include exact amount and skip tax-deductibility language. Campaign reports never fabricate metrics.

Gotcha that bit me: money is integer cents, not float. Convert to display text once at the prompt boundary.

Client uses bounded retries. Exponential backoff on HTTP 429. Routed request stays one chat completion from our side.

## Verify before changing prompts

Create an environment and run the focused test:

```bash
python -m venv .venv
. .venv/bin/activate
pip install -e '.[test]'
pytest -q
```

Test sends a donor receipt for`12500`cents. Expects`USD 125.00`,`model="auto"`, and the compliance boundary in the outgoing instruction. No API key or network call required.

## Scope

Repo drafts text and serves one HTTP endpoint. Delivery, donor-system persistence, approvals, and identity controls remain with the surrounding nonprofit application.

## License

MIT

## Wiring it up for real: Nonprofit Model Failover

Minimal version above. For production use Nonprofit Model Failover.

**Account & key**

**Nonprofit Model Failover:** Grab a key at the [Infrai console](https://infrai.cc) — one key and one bill for AI, email, storage and the rest, all plain REST. Billing & account docs:https://docs.infrai.cc.

**Nonprofit Model Failover: AI calls & cost**
- **Nonprofit Model Failover:** AI is OpenAI-compatible: keep your OpenAI client, just set`base_url="https://api.infrai.cc/v1"`.`model:"auto"`routes to the best/cheapest live vendor; pin`"deepseek-chat"`/`"gpt-4o-mini"`when you need to.
- **Nonprofit Model Failover:** Every response carries cost/vendor in the extra`infrai`field +`X-Infrai-*`headers; pick the cheapest model that works and watch`GET /v1/account/usage`.