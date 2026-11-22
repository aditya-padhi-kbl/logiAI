from pydantic import BaseModel, Field
from groq import AsyncGroq
import os
import json
import asyncio
from app.schemas.ai import StrictModel
class ShipmentFinding(StrictModel):
    observation: str
    supporting_event_ids: list[str]


class ShipmentExplanation(StrictModel):
    explanation: str = Field(min_length=1)
    findings: list[ShipmentFinding]

schema = ShipmentExplanation.model_json_schema()
print(json.dumps(schema, indent=2))

finding_schema = schema["$defs"]["ShipmentFinding"]

schema["properties"]["findings"]["items"] = finding_schema

del schema["$defs"]

client = AsyncGroq(
    api_key=os.environ["GROQ_API_KEY"],
)

MODEL = os.environ.get('GROQ_MODEL', "openai/gpt-oss-20b",)

async def test_schema() -> None:
    response = await client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a shipment investigation assistant. "
                    "Return only information supported by the supplied data."
                ),
            },
            {
                "role": "user",
                "content": """
                Shipment data:
                - Event E1: Shipment picked up.
                - Event E2: Shipment delayed.

                Explain the shipment status and provide supporting findings.
                """,
            },
        ],
        response_format={
            "type": "json_schema",
            "json_schema": {
                "name": "shipment_explanation",
                "strict": True,
                "schema": schema,
            },
        },
    )

    print(response.choices[0].message.content)



async def main() -> None:
    try:
        await test_schema()
    finally:
        await client.close()

if __name__ == "__main__":
    asyncio.run(main())