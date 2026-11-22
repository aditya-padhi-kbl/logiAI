from uuid import UUID

from fastapi import APIRouter, HTTPException
from app.api.dependencies.dependecies import SessionDep, ShipmentExplanationServiceDep
from app.schemas.ai import ShipmentExplanation, ExplainShipmentRequest
from app.services.shipments import NotFoundError
ai_router = APIRouter(prefix="/api/ai", tags=["ai"])





@ai_router.post("/shipments/{shipment_id}/explanations")
async def create_shipment_explanation(
    shipment_id: UUID,
    payload: ExplainShipmentRequest,
    session: SessionDep,
    service: ShipmentExplanationServiceDep
) -> ShipmentExplanation:
    try:
        return await service.explain(session, shipment_id, payload.prompt)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
