"""Typed nonprofit writing requests routed across model vendors by Infrai."""

from __future__ import annotations

import os
from typing import Literal, Protocol

from openai import OpenAI
from pydantic import BaseModel, Field


class DonorReceiptRequest(BaseModel):
    kind: Literal["donor_receipt"]
    donor_name: str = Field(min_length=1)
    amount_cents: int = Field(gt=0)
    campaign_name: str = Field(min_length=1)
    contribution_date: str = Field(min_length=1)


class VolunteerReminderRequest(BaseModel):
    kind: Literal["volunteer_reminder"]
    volunteer_name: str = Field(min_length=1)
    shift_name: str = Field(min_length=1)
    starts_at: str = Field(min_length=1)


class CampaignReportRequest(BaseModel):
    kind: Literal["campaign_report"]
    campaign_name: str = Field(min_length=1)
    donations_cents: int = Field(ge=0)
    volunteer_hours: int = Field(ge=0)
    reporting_period: str = Field(min_length=1)


NonprofitRequest = DonorReceiptRequest | VolunteerReminderRequest | CampaignReportRequest


class DraftResponse(BaseModel):
    kind: str
    text: str


class CompletionPort(Protocol):
    def create(self, **kwargs: object) -> object:
        pass


def build_client() -> OpenAI:
    # The official client retries 429 responses with exponential backoff.
    return OpenAI(
        base_url="https://api.infrai.cc/v1",
        api_key=os.environ["INFRAI_API_KEY"],
        max_retries=3,
        timeout=30.0,
    )


def _instruction(request: NonprofitRequest) -> str:
    if isinstance(request, DonorReceiptRequest):
        amount = f"{request.amount_cents / 100:.2f}"
        return (
            "Draft a donor receipt acknowledgement. "
            f"Donor: {request.donor_name}. Amount: USD {amount}. "
            f"Campaign: {request.campaign_name}. Date: {request.contribution_date}. "
            "State the recorded facts only. Do not make tax-deductibility claims."
        )
    if isinstance(request, VolunteerReminderRequest):
        return (
            "Draft a concise volunteer shift reminder. "
            f"Volunteer: {request.volunteer_name}. Shift: {request.shift_name}. "
            f"Start: {request.starts_at}. Ask the volunteer to reply if plans change."
        )
    return (
        "Draft a factual campaign report for internal review. "
        f"Campaign: {request.campaign_name}. Period: {request.reporting_period}. "
        f"Donations: USD {request.donations_cents / 100:.2f}. "
        f"Volunteer hours: {request.volunteer_hours}. Do not infer missing metrics."
    )


def draft_nonprofit_message(
    request: NonprofitRequest, completions: CompletionPort | None = None
) -> DraftResponse:
    endpoint = completions or build_client().chat.completions
    result = endpoint.create(
        model="auto",
        messages=[
            {"role": "system", "content": "Write calm, audit-friendly nonprofit communications."},
            {"role": "user", "content": _instruction(request)},
        ],
    )
    text = result.choices[0].message.content
    if not text:
        raise ValueError("The completion did not contain text")
    return DraftResponse(kind=request.kind, text=text)
