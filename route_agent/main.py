from fastapi import FastAPI
from pydantic import BaseModel

from tools.routes import (
    get_utilization,
    get_demand_change,
    get_underutilized_routes,
)


app = FastAPI(title="Route Agent")


class RouteInvestigationRequest(BaseModel):
    city: str


@app.get("/health")
def health():

    return {
        "status": "ok",
        "agent": "route_agent"
    }


@app.post("/investigate")
def investigate(
    request: RouteInvestigationRequest
):

    city = request.city

    utilization = get_utilization(city)

    demand = get_demand_change(city)

    routes = get_underutilized_routes(city)

    return {

        "agent": "route_agent",

        "city": city,

        "finding": {

            "utilization": utilization,

            "demand": demand,

            "underutilized_route_count":
                len(routes["routes"]),

            "underutilized_routes":
                routes["routes"]
        },

        "evidence": [

            {
                "source": "get_utilization",
                "data": utilization
            },

            {
                "source": "get_demand_change",
                "data": demand
            },

            {
                "source": "get_underutilized_routes",
                "data": routes
            }

        ]
    }