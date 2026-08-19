from fastapi import FastAPI
from pydantic import BaseModel

from tools.routes import (
    get_underutilized_routes,
)

from tools.simulation import (
    simulate_route_consolidation,
)


app = FastAPI(
    title="Recommendation Agent"
)


class RecommendationRequest(BaseModel):

    city: str


@app.get("/health")
def health():

    return {
        "status": "ok",
        "agent": "recommendation_agent"
    }


@app.post("/recommend")
def recommend(
    request: RecommendationRequest
):

    city = request.city

    routes = get_underutilized_routes(city)

    underutilized = routes["routes"]

    if not underutilized:

        return {
            "agent": "recommendation_agent",
            "recommendation": None,
            "reason": "No consolidation candidates found."
        }


    # Mock recommendation logic.
    #
    # In a real system this would be an optimization
    # algorithm considering capacity, pickup times,
    # employee constraints, etc.

    current_vehicles = len(underutilized)

    recommended_vehicles = max(
        1,
        current_vehicles - 1
    )


    simulation = simulate_route_consolidation(

        current_vehicles=current_vehicles,

        recommended_vehicles=recommended_vehicles,

        cost_per_vehicle=75000
    )


    return {

        "agent": "recommendation_agent",

        "recommendation": {

            "action":
                "Consolidate low-utilization routes",

            "city": city,

            "affected_routes": [
                route["route_id"]
                for route in underutilized
            ],

            "simulation": simulation

        }

    }