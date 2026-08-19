import os

import requests

from fastapi import FastAPI
from pydantic import BaseModel


app = FastAPI(
    title="Mobility Supervisor"
)


COST_AGENT_URL = os.getenv(
    "COST_AGENT_URL",
    "http://localhost:8001"
)

ROUTE_AGENT_URL = os.getenv(
    "ROUTE_AGENT_URL",
    "http://localhost:8002"
)

RECOMMENDATION_AGENT_URL = os.getenv(
    "RECOMMENDATION_AGENT_URL",
    "http://localhost:8003"
)


class InvestigationRequest(BaseModel):

    question: str


@app.get("/health")
def health():

    return {
        "status": "ok",
        "agent": "supervisor"
    }


@app.post("/investigate")
def investigate(
    request: InvestigationRequest
):

    print(
        f"Investigating: {request.question}"
    )


    # ========================================================
    # STEP 1
    # Ask Cost Agent
    # ========================================================

    cost_response = requests.post(

        f"{COST_AGENT_URL}/investigate",

        json={
            "question": request.question
        },

        timeout=30
    )

    cost_result = cost_response.json()


    # ========================================================
    # STEP 2
    # Determine the city that needs investigation
    # ========================================================

    city = (
        cost_result["finding"]
        ["largest_contributor"]
        ["city"]
    )


    # ========================================================
    # STEP 3
    # Ask Route Agent
    # ========================================================

    route_response = requests.post(

        f"{ROUTE_AGENT_URL}/investigate",

        json={
            "city": city
        },

        timeout=30
    )

    route_result = route_response.json()


    # ========================================================
    # STEP 4
    # Ask Recommendation Agent
    # ========================================================

    recommendation_response = requests.post(

        f"{RECOMMENDATION_AGENT_URL}/recommend",

        json={
            "city": city
        },

        timeout=30
    )

    recommendation_result = (
        recommendation_response.json()
    )


    # ========================================================
    # FINAL RESULT
    # ========================================================

    return {

        "question": request.question,

        "investigation": {

            "cost": cost_result,

            "routes": route_result,

            "recommendation":
                recommendation_result

        }

    }