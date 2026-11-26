from app.services.llm.protocol import LLMProvider
from typing import Annotated
from fastapi import Request, Depends
from app.services.shipmentExplanationService import ShipmentExplanationService
from app.services.shipmentInvestigationService import ShipmentInvestigationService

from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_session

def get_llm_provider(request: Request) -> LLMProvider:
    return request.app.state.llm_provider

LLMProviderDep = Annotated[
    LLMProvider,
    Depends(get_llm_provider)
]


SessionDep = Annotated[
    AsyncSession,
    Depends(get_session)
]

def get_shipment_explanation_service(llm: LLMProviderDep) -> ShipmentExplanationService:
    return ShipmentExplanationService(llm=llm, shipment_investigation_service=ShipmentInvestigationService())

ShipmentExplanationServiceDep = Annotated[
    ShipmentExplanationService,
    Depends(get_shipment_explanation_service)
]

