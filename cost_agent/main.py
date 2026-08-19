import os

from fastapi import FastAPI
from openai import OpenAI
from pydantic import BaseModel

from tools.cost import (
    get_cost_summary,
    get_cost_by_city,
)


app = FastAPI(title="Cost Agent")


client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.environ["OPENROUTER_API_KEY"],
)


class InvestigationRequest(BaseModel):
    question: str


@app.get("/health")
def health():
    return {
        "status": "ok",
        "agent": "cost_agent"
    }


@app.post("/investigate")
def investigate(request: InvestigationRequest):

    cost_summary = get_cost_summary()
    cost_by_city = get_cost_by_city()

    return {
        "agent": "cost_agent",
        "question": request.question,

        "finding": {
            "type": "cost_anomaly",

            "current_cost": cost_summary["current_month"],

            "previous_cost": cost_summary["previous_month"],

            "increase": cost_summary["increase"],

            "increase_percentage":
                cost_summary["increase_percentage"],

            "largest_contributor": max(
                cost_by_city,
                key=lambda city: city["increase"]
            )
        },

        "evidence": [
            {
                "source": "get_cost_summary",
                "data": cost_summary
            },
            {
                "source": "get_cost_by_city",
                "data": cost_by_city
            }
        ]
    }