import os
import json

from fastapi import FastAPI
from pydantic import BaseModel
from openai import OpenAI

from tools.routes import (
    get_utilization,
    get_demand_change,
    get_underutilized_routes
)


app = FastAPI(
    title="Route Agent"
)


# ============================================================
# LLM
# ============================================================

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.environ["OPENROUTER_API_KEY"],
)


class RouteInvestigationRequest(BaseModel):

    city: str


# ============================================================
# ROUTE TOOLS
# ============================================================

tools = [

    {
        "type": "function",

        "function": {

            "name": "get_utilization",

            "description": (
                "Get previous and current vehicle "
                "utilization for a city."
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

            "name": "get_demand_change",

            "description": (
                "Get transportation demand changes "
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

            "name": "get_underutilized_routes",

            "description": (
                "Find transportation routes with "
                "low utilization."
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

    }

]


# ============================================================
# TOOL REGISTRY
# ============================================================

available_tools = {

    "get_utilization":
        get_utilization,

    "get_demand_change":
        get_demand_change,

    "get_underutilized_routes":
        get_underutilized_routes

}


# ============================================================
# HEALTH
# ============================================================

@app.get("/health")
def health():

    return {

        "status": "ok",

        "agent": "route_agent"

    }


# ============================================================
# INVESTIGATION
# ============================================================

@app.post("/investigate")
def investigate(
    request: RouteInvestigationRequest
):

    city = request.city


    messages = [

        {
            "role": "system",

            "content": """
You are the Route Operations Specialist Agent.

Your responsibility is to investigate transportation
route efficiency for a specific city.

Available tools:

- get_utilization
- get_demand_change
- get_underutilized_routes

Rules:

1. Use tools to obtain factual information.

2. Do not invent numbers.

3. Investigate the relationship between demand,
   utilization, and route efficiency.

4. If utilization is poor, investigate the
   underlying demand and routes.

5. Do not make recommendations.

6. Produce a factual operational finding.

7. Clearly identify:
   - Utilization situation
   - Demand situation
   - Underutilized routes
   - Likely operational cause
   - Evidence
   - Uncertainty
"""
        },

        {
            "role": "user",

            "content":
                f"Investigate route efficiency in {city}."

        }

    ]


    evidence = []

    tool_calls_made = []


    # ========================================================
    # SPECIALIST LOOP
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
                f"[Route Agent] "
                f"Tool: {tool_name}"
            )


            evidence.append({

                "source": tool_name,

                "arguments": arguments,

                "data": result

            })


            tool_calls_made.append({

                "tool": tool_name,

                "arguments": arguments

            })


            messages.append({

                "role": "tool",

                "tool_call_id":
                    tool_call.id,

                "content":
                    json.dumps(result)

            })


    # ========================================================
    # RESULT
    # ========================================================

    return {

        "agent": "route_agent",

        "city": city,

        "finding": message.content,

        "evidence": evidence,

        "tools_used": tool_calls_made

    }