from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy import text
from groq import AsyncGroq
from app.api.routes import router
from app.api.ai.ai_routes import ai_router

from app.core.config import settings
from app.db.session import engine
from app.services.llm.groq_provider import GroqProvider
from app.services.shipmentExplanationService import ShipmentExplanationService
from app.services.shipmentInvestigationService import ShipmentInvestigationService


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:

    groq_client = AsyncGroq(
        api_key=settings.groq_api_key
    )
    llm_provider = GroqProvider(groq_client, settings.groq_model)
    app.state.llm_provider = llm_provider
    app.state.shipment_explanation_service = ShipmentExplanationService(
        llm_provider, ShipmentInvestigationService()
    )
    try:
        async with engine.connect() as connection:
            await connection.execute(text("SELECT 1"))
        yield
    finally:
        try:
            await groq_client.close()
        finally:
            await engine.dispose()


app = FastAPI(title="LogiAI API", version="0.1.0", lifespan=lifespan)
app.include_router(router)
app.include_router(ai_router)

@app.get("/health")
async def health() -> dict[str, str]:
    return {
        "status": "ok", 
        "service": settings.app_name
        }
