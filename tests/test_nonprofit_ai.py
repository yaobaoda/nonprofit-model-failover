from types import SimpleNamespace

from nonprofit_ai import DonorReceiptRequest, draft_nonprofit_message


class RecordingCompletions:
    def __init__(self) -> None:
        self.call: dict[str, object] = {}

    def create(self, **kwargs: object) -> object:
        self.call = kwargs
        message = SimpleNamespace(content="Thank you for your recorded contribution of USD 125.00.")
        return SimpleNamespace(choices=[SimpleNamespace(message=message)])


def test_receipt_preserves_amount_and_compliance_boundary() -> None:
    completions = RecordingCompletions()
    request = DonorReceiptRequest(
        kind="donor_receipt",
        donor_name="Avery Chen",
        amount_cents=12500,
        campaign_name="Community Pantry",
        contribution_date="2026-08-15",
    )

    response = draft_nonprofit_message(request, completions)

    assert response.kind == "donor_receipt"
    assert "USD 125.00" in response.text
    assert completions.call["model"] == "auto"
    user_prompt = completions.call["messages"][1]["content"]
    assert "USD 125.00" in user_prompt
    assert "Do not make tax-deductibility claims" in user_prompt
