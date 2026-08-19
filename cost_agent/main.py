import os
import json

from fastapi import FastAPI
from pydantic import BaseModel
from openai import OpenAI

from tools.cost import (
    get_cost_summary,
    get_cost_by_city
)


app = FastAPI(
    title="Cost Agent"
)


# ============================================================
# LLM
# ============================================================

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.environ["OPENROUTER_API_KEY"],
)


# ============================================================
# REQUEST
# ============================================================

class InvestigationRequest(BaseModel):

    question: str


# ============================================================
# TOOLS AVAILABLE TO COST AGENT
# ============================================================

tools = [

    {
        "type": "function",

        "function": {

            "name": "get_cost_summary",

            "description": (
                "Get current and previous transportation "
                "cost and the percentage increase."
            ),

            "parameters": {

                "type": "object",

                "properties": {},

                "required": []

            }

        }

    },

    {
        "type": "function",

        "function": {

            "name": "get_cost_by_city",

            "description": (
                "Get transportation cost changes broken "
                "down by city."
            ),

            "parameters": {

                "type": "object",

                "properties": {},

                "required": []

            }

        }

    }

]


# ============================================================
# TOOL REGISTRY
# ============================================================

available_tools = {

    "get_cost_summary":
        get_cost_summary,

    "get_cost_by_city":
        get_cost_by_city

}


# ============================================================
# HEALTH
# ============================================================

@app.get("/health")
def health():

    return {

        "status": "ok",

        "agent": "cost_agent"

    }


# ============================================================
# INVESTIGATION
# ============================================================

@app.post("/investigate")
def investigate(
    request: InvestigationRequest
):

    messages = [

        {
            "role": "system",

            "content": """
You are the Cost Analysis Specialist Agent.

Your responsibility is to investigate transportation
cost-related questions.

Available tools:

- get_cost_summary
- get_cost_by_city

Rules:

1. Use tools to obtain factual information.

2. Do not invent numbers.

3. Decide which tools are necessary to answer
   the question.

4. If one tool reveals an important anomaly,
   investigate further.

5. Do not make recommendations.

6. Your job is to produce a factual cost finding.

7. Clearly identify:
   - What happened
   - Magnitude of the change
   - Main contributor
   - Evidence
   - Remaining uncertainty
"""
        },

        {
            "role": "user",

            "content": request.question

        }

    ]


    evidence = []

    tool_calls_made = []


    # ========================================================
    # SPECIALIST AGENT LOOP
    # ========================================================

    while True:

        response = client.chat.completions.create(

            model="openrouter/free",

            messages=messages,

            tools=tools

        )

        message = response.choices[0].message

        messages.append(message)


        # ----------------------------------------------------
        # Finished
        # ----------------------------------------------------

        if not message.tool_calls:

            break


        # ----------------------------------------------------
        # Execute tools
        # ----------------------------------------------------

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
                f"[Cost Agent] "
                f"Tool: {tool_name}"
            )


            # Save evidence

            evidence.append({

                "source": tool_name,

                "arguments": arguments,

                "data": result

            })


            tool_calls_made.append({

                "tool": tool_name,

                "arguments": arguments

            })


            # Return result to LLM

            messages.append({

                "role": "tool",

                "tool_call_id":
                    tool_call.id,

                "content":
                    json.dumps(result)

            })


    # ========================================================
    # RETURN SPECIALIST FINDING
    # ========================================================

    return {

        "agent": "cost_agent",

        "finding": message.content,

        "evidence": evidence,

        "tools_used": tool_calls_made

    }