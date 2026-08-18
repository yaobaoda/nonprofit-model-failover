"""HTTP service for nonprofit communications."""

from fastapi import FastAPI

from nonprofit_ai import DraftResponse, NonprofitRequest, draft_nonprofit_message

service = FastAPI(title="Nonprofit AI failover service")


@service.post("/draft", response_model=DraftResponse)
def create_draft(request: NonprofitRequest) -> DraftResponse:
    return draft_nonprofit_message(request)
