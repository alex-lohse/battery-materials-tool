#basic importing libraries and such

import streamlit as st
import requests
import anthropic

#API keys and other important information - stored secretly.

MP_API_KEY = st.secrets["MP_API_KEY"]
ANTHROPIC_API_KEY = st.secrets["ANTHROPIC_API_KEY"]
 
BASE_URL = "https://api.materialsproject.org"

# materials project functions
# Fetches Li, Na, and K electrode materials.

#ai functions

client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

tools = [
    {
        "name": "fetch_electrode_materials",
        "description": "Fetches battery electrode materials from the Materials Project database. Use this to get real data about battery materials when answering questions about battery chemistries.",
        "input_schema": {
            "type": "object",
            "properties": {
                "working_ion": {
                    "type": "string",
                    "description": "The working ion to filter by. Options: Li, Na, K, Ca, Mg, Al"
                },
                "sort_by": {
                    "type": "string",
                    "description": "Field to sort results by. Options: energy_grav, capacity_grav, average_voltage",
                    "enum": ["energy_grav", "capacity_grav", "average_voltage"]
                },
                "limit": {
                    "type": "integer",
                    "description": "Number of results to return. Default 10, max 20."
                }
            },
            "required": ["working_ion"]
        }
    }
]

SYSTEM_PROMPT = """You are a battery materials research assistant.
Always use the fetch_electrode_materials tool to get real data before answering.
Cite specific materials from the data.
Stability values represent energy above hull in eV/atom.
Values below 0.1 are stable, 0.1-0.2 are marginally stable, above 0.2 are unstable.
Always apply these thresholds when reasoning about stability."""


def fmt(x, spec=".2f"):
    return format(x, spec) if isinstance(x, (int, float)) else "N/A"

def fetch_electrode_materials(working_ion, sort_by="energy_grav", limit=10):
    response = requests.get(
        f"{BASE_URL}/materials/insertion_electrodes/",
        headers={"X-API-KEY": MP_API_KEY},
        params={
            "_per_page": limit,
            "_fields": "battery_id,average_voltage,capacity_grav,energy_grav,working_ion,stability_charge,stability_discharge",
            "working_ion": working_ion,
            "average_voltage_min": 1.0,
            "average_voltage_max": 5.0,
            "_sort_fields": f"-{sort_by}",
        },
    )
    data = response.json().get("data", [])
    if not data:
        return "No materials found."
    result = f"Found {len(data)} {working_ion} electrode materials:\n\n"
    for mat in data:
        result += (
            f"  {mat.get('battery_id', '?')}: "
            f"voltage={fmt(mat.get('average_voltage'))}V, "
            f"capacity={fmt(mat.get('capacity_grav'), '.1f')} mAh/g, "
            f"energy={fmt(mat.get('energy_grav'), '.1f')} Wh/kg, "
            f"stability={mat.get('stability_charge', 'N/A')}/{mat.get('stability_discharge', 'N/A')}\n"
        )
    return result

def ask_claude(question):
    messages = [{"role": "user", "content": question}]
    response = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=1024,
        tools=tools,
        messages=messages,
        system=SYSTEM_PROMPT
    )
    while response.stop_reason == "tool_use":
        # Handle ALL tool calls in this response, not just the first one
        tool_results = []
        for block in response.content:
            if block.type == "tool_use":
                tool_result = fetch_electrode_materials(**block.input)
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": tool_result
                })
        messages = [
            {"role": "user", "content": question},
            {"role": "assistant", "content": response.content},
            {"role": "user", "content": tool_results}
        ]
        response = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=1024,
            tools=tools,
            messages=messages,
            system=SYSTEM_PROMPT
        )
    return next(block.text for block in response.content if hasattr(block, "text"))

#streamlit interface

st.title("Battery Materials Research Assistant")
st.write("Ask questions about battery electrode materials using real data from the Materials Project database.")
 
st.info("**Example questions:**\n"
        "- What are the top lithium electrode materials by energy density?\n"
        "- Compare the best sodium and potassium materials\n"
        "- Which magnesium materials have good stability and high voltage?")
 
question = st.text_input("Ask a question about battery materials:")
 
if st.button("Search"):
    if question:
        with st.spinner("Fetching real data and generating answer..."):
            answer = ask_claude(question)
        st.markdown(answer)
    else:
        st.warning("Please enter a question first.")
