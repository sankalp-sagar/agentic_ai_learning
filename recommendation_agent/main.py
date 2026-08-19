import os
import json

from fastapi import FastAPI
from pydantic import BaseModel
from openai import OpenAI

from tools.routes import (
    get_underutilized_routes
)

from tools.simulation import (
    simulate_route_consolidation
)


app = FastAPI(
    title="Recommendation Agent"
)


client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.environ["OPENROUTER_API_KEY"],
)


class RecommendationRequest(BaseModel):

    city: str


# ============================================================
# TOOLS
# ============================================================

tools = [

    {
        "type": "function",

        "function": {

            "name":
                "get_underutilized_routes",

            "description": (
                "Find underutilized routes "
                "for a city."
            ),

            "parameters": {

                "type": "object",

                "properties": {

                    "city": {
                        "type": "string"
                    }

                },

                "required": ["city"]

            }

        }

    },

    {
        "type": "function",

        "function": {

            "name":
                "simulate_route_consolidation",

            "description": (
                "Simulate the financial and operational "
                "impact of reducing vehicle count."
            ),

            "parameters": {

                "type": "object",

                "properties": {

                    "current_vehicles": {
                        "type": "integer"
                    },

                    "recommended_vehicles": {
                        "type": "integer"
                    },

                    "cost_per_vehicle": {
                        "type": "number"
                    }

                },

                "required": [
                    "current_vehicles",
                    "recommended_vehicles"
                ]

            }

        }

    }

]


available_tools = {

    "get_underutilized_routes":
        get_underutilized_routes,

    "simulate_route_consolidation":
        simulate_route_consolidation

}


@app.get("/health")
def health():

    return {

        "status": "ok",

        "agent":
            "recommendation_agent"

    }


@app.post("/recommend")
def recommend(
    request: RecommendationRequest
):

    city = request.city


    messages = [

        {
            "role": "system",

            "content": """
You are the Recommendation Specialist Agent.

Your responsibility is to determine whether
there is a reasonable operational action that
could improve the transportation situation.

Available tools:

- get_underutilized_routes
- simulate_route_consolidation

Rules:

1. Investigate before recommending.

2. Never invent financial numbers.

3. Use simulation tools to calculate impact.

4. Do not claim savings unless the simulation
   returned the savings.

5. Consider employee experience.

6. Recommendations must be supported by evidence.

7. Clearly explain:
   - Recommended action
   - Why it is recommended
   - Affected routes
   - Simulation result
   - Risks / uncertainty
"""
        },

        {
            "role": "user",

            "content":
                f"Find an operational improvement "
                f"opportunity in {city}."

        }

    ]


    evidence = []

    simulations = []


    # ========================================================
    # AGENT LOOP
    # ========================================================

    while True:

        response = client.chat.completions.create(

            model="openrouter/free",

            messages=messages,

            tools=tools

        )

        message = response.choices[0].message

        messages.append(message)


        if not message.tool_calls:

            break


        for tool_call in message.tool_calls:

            tool_name = tool_call.function.name

            arguments = json.loads(
                tool_call.function.arguments
            )


            function = available_tools.get(
                tool_name
            )


            if function is None:

                result = {
                    "error":
                        f"Unknown tool: {tool_name}"
                }

            else:

                result = function(
                    **arguments
                )


            print(
                f"[Recommendation Agent] "
                f"Tool: {tool_name}"
            )


            evidence.append({

                "source": tool_name,

                "arguments": arguments,

                "data": result

            })


            if (
                tool_name ==
                "simulate_route_consolidation"
            ):

                simulations.append(result)


            messages.append({

                "role": "tool",

                "tool_call_id":
                    tool_call.id,

                "content":
                    json.dumps(result)

            })


    return {

        "agent":
            "recommendation_agent",

        "city":
            city,

        "recommendation":
            message.content,

        "evidence":
            evidence,

        "simulations":
            simulations

    }