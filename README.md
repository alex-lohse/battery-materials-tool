
*https://battery-materials-tool.streamlit.app/#battery-materials-research-assistant*


# battery-materials-tool
AI-powered battery electrode materials natural language research assistant using the Materials Project API.

*"Compare potassium and sodium materials in terms of energy density"*

*"What are the most stable sodium electrodes?"*

## Why is this useful?

When doing battery chemistry research, Claude has been invaluable to bounce ideas off of, recommend perspectives I hadn't previously considered, and point me towards papers filled with useful data. However, there's a reason I'm asking Claude to pull out papers for me and not just asking it data-focused questions myself. AI models tend to confidently hallucinate when asked for the actual numbers, and even if their data is accurate, it may be out of date - and there's no way to reliably check. Thus, instead of trusting the model's memory, this battery materials tool uses retrieval-augmented generation (RAG) applied to a real materials-science workflow: the AI is forced to fetch authoritative data before it answers, so it can't hallucinate material properties. All data is sourced directly from the Materials Project.

## How it works:

The app works in three parts: managing the data layer that you would typically have to manually sift through, linking the AI to this data to do the selection for you, and then tying it all together in a user-friendly Streamlit interface.


### 1. The Data
   
   A single function, `fetch_electrode_materials()`, queries the Materials Project's insertion-electrode endpoint. It filters by working ion `(Li, Na, K, Ca, Mg, Al)`, restricts to a realistic voltage window, sorts by the metric of interest, and returns a clean text summary of the top materials with their voltage, gravimetric capacity, energy density, and stability. When making this, I made sure I was able to do all of this manually first so that the AI isn't inventing anything; it's just increasing efficiency.


### 2. Claude
   
   Before any questions are asked, Claude is given a set of tools in `fetch_electrode_materials()` which are linked to actual Materials Project functions and properties. These tools and definitions describe different areas of the raw Materials Project data for Claude so that it can make an informed decision on when and how to deploy these tools. Claude is also given a prompt to ensure that it is only fetching legitimate data results and that it is not misleading the user about semi-subjective properties such as stability.

   Then, when Claude is prompted, it considers the user's request and then makes as many calls to the Materials Project data as it needs to answer the question (`tool_use`). When it is done pulling the tools that it needs, it reconsiders the question with the actual data and then gives the user a natural language answer to their question supported with real data from the Materials Project.


### 3. Streamlit

   All of this information is then presented in a simple Streamlit interface that is user-intuitive.


## Tech stack:

- **Python**
- **Streamlit** — web interface
- **Materials Project API** (`requests`) — scientific data source
- **Anthropic Claude API** (tool use / function calling) — reasoning layer


## Skills demonstrated:

- Integrating a third-party scientific REST API (auth, query params, field selection, sorting)
- Implementing LLM tool use / function calling and an agentic loop
- Applying the RAG pattern to keep AI answers grounded in real data
- Building and deploying a usable web app with Streamlit
- Secrets management (API keys via Streamlit's secret manager, never committed)
- Translating a domain problem (battery chemistry comparison) into a data + AI product
