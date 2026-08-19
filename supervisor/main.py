import os
import json
import requests

from fastapi import FastAPI
from pydantic import BaseModel
from openai import OpenAI


app = FastAPI(
    title="Mobility Supervisor"
)


# ============================================================
# CONFIGURATION
# ============================================================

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


# ============================================================
# LLM
# ============================================================

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.environ["OPENROUTER_API_KEY"],
)


# ============================================================
# REQUEST MODEL
# ============================================================

class InvestigationRequest(BaseModel):
    question: str


# ============================================================
# AGENT TOOLS
# ============================================================

agent_tools = [

    {
        "type": "function",
        "function": {
            "name": "ask_cost_agent",

            "description": (
                "Ask the Cost Agent to investigate transportation "
                "cost anomalies, cost changes, and city-level "
                "cost contributions."
            ),

            "parameters": {
                "type": "object",
                "properties": {
                    "question": {
                        "type": "string",
                        "description": (
                            "The cost-related question to investigate."
                        )
                    }
                },
                "required": ["question"]
            }
        }
    },

    {
        "type": "function",
        "function": {
            "name": "ask_route_agent",

            "description": (
                "Ask the Route Agent to investigate vehicle "
                "utilization, demand changes, and underutilized "
                "routes for a city."
            ),

            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": (
                            "The city that should be investigated."
                        )
                    }
                },
                "required": ["city"]
            }
        }
    },

    {
        "type": "function",
        "function": {
            "name": "ask_recommendation_agent",

            "description": (
                "Ask the Recommendation Agent to identify "
                "operational actions and simulate their impact "
                "for a city."
            ),

            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": (
                            "The city for which a recommendation "
                            "should be generated."
                        )
                    }
                },
                "required": ["city"]
            }
        }
    }
]


# ============================================================
# AGENT CALLERS
# ============================================================

def ask_cost_agent(question):

    response = requests.post(
        f"{COST_AGENT_URL}/investigate",

        json={
            "question": question
        },

        timeout=30
    )

    response.raise_for_status()

    return response.json()


def ask_route_agent(city):

    response = requests.post(
        f"{ROUTE_AGENT_URL}/investigate",

        json={
            "city": city
        },

        timeout=30
    )

    response.raise_for_status()

    return response.json()


def ask_recommendation_agent(city):

    response = requests.post(
        f"{RECOMMENDATION_AGENT_URL}/recommend",

        json={
            "city": city
        },

        timeout=30
    )

    response.raise_for_status()

    return response.json()


# ============================================================
# AGENT REGISTRY
# ============================================================

available_agents = {

    "ask_cost_agent": ask_cost_agent,

    "ask_route_agent": ask_route_agent,

    "ask_recommendation_agent":
        ask_recommendation_agent
}


# ============================================================
# HEALTH
# ============================================================

@app.get("/health")
def health():

    return {
        "status": "ok",
        "agent": "supervisor"
    }


# ============================================================
# INVESTIGATION
# ============================================================

@app.post("/investigate")
def investigate(
    request: InvestigationRequest
):

    question = request.question


    # --------------------------------------------------------
    # Conversation state for the Supervisor LLM
    # --------------------------------------------------------

    messages = [

        {
            "role": "system",

            "content": """
You are the Supervisor Agent for an enterprise
transportation intelligence system.

Your job is to coordinate specialist agents.

Available specialists:

1. Cost Agent
   - Investigates transportation costs.
   - Identifies cities contributing to cost changes.

2. Route Agent
   - Investigates utilization.
   - Investigates demand.
   - Identifies underutilized routes.

3. Recommendation Agent
   - Finds operational recommendations.
   - Simulates the financial and operational impact.

Your responsibilities:

1. Understand the user's question.

2. Decide which specialist agent should investigate.

3. Use the result from one agent to decide whether
   another specialist is needed.

4. Do not invent facts or numbers.

5. Do not answer the user's question until you have
   gathered enough evidence.

6. When you have enough evidence, provide a concise
   business-oriented answer.

7. Clearly distinguish:
   - Facts
   - Root cause
   - Recommendation
   - Expected impact

8. Do not perform calculations yourself if a specialist
   can provide the required information.

Think of specialist agents as tools that you can call.
"""
        },

        {
            "role": "user",

            "content": question
        }

    ]


    # --------------------------------------------------------
    # Keep track of what happened
    # --------------------------------------------------------

    investigation = {

        "question": question,

        "agent_calls": [],

        "evidence": []

    }


    # --------------------------------------------------------
    # Supervisor loop
    # --------------------------------------------------------

    while True:

        print("\n")
        print("=" * 60)
        print("SUPERVISOR LLM")
        print("=" * 60)


        response = client.chat.completions.create(

            model="openrouter/free",

            messages=messages,

            tools=agent_tools

        )


        message = response.choices[0].message


        # Save Supervisor's message
        messages.append(message)


        # ----------------------------------------------------
        # No more agent calls
        # ----------------------------------------------------

        if not message.tool_calls:

            final_answer = message.content

            break


        # ----------------------------------------------------
        # Execute specialist agents
        # ----------------------------------------------------

        for tool_call in message.tool_calls:

            agent_name = tool_call.function.name

            arguments = json.loads(
                tool_call.function.arguments
            )


            print("\nSupervisor delegated:")

            print(
                f"  Agent: {agent_name}"
            )

            print(
                f"  Arguments: {arguments}"
            )


            agent_function = available_agents.get(
                agent_name
            )


            if agent_function is None:

                result = {
                    "error": (
                        f"Unknown agent: {agent_name}"
                    )
                }

            else:

                try:

                    result = agent_function(
                        **arguments
                    )

                except Exception as error:

                    result = {
                        "error": str(error)
                    }


            print("\nAgent returned:")

            print(
                json.dumps(
                    result,
                    indent=2
                )
            )


            # ------------------------------------------------
            # Save orchestration state
            # ------------------------------------------------

            investigation["agent_calls"].append({

                "agent": agent_name,

                "arguments": arguments

            })


            investigation["evidence"].append({

                "agent": agent_name,

                "result": result

            })


            # ------------------------------------------------
            # Return specialist result to Supervisor
            # ------------------------------------------------

            messages.append({

                "role": "tool",

                "tool_call_id": tool_call.id,

                "content": json.dumps(result)

            })


    # ========================================================
    # FINAL RESPONSE
    # ========================================================

    return {

        "question": question,

        "answer": final_answer,

        "investigation": investigation

    }