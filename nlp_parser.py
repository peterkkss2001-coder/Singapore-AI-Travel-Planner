import json

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

# ==========================================
# LOAD ENVIRONMENT VARIABLES
# ==========================================

load_dotenv()

# ==========================================
# INITIALIZE LLM
# ==========================================

llm = ChatOpenAI(
    model="gpt-5.5",
    temperature=0
)

# ==========================================
# NLP EXTRACTION FUNCTION
# ==========================================

def extract_travel_info(user_input, locations_df):

    # ======================================
    # AVAILABLE LOCATIONS
    # ======================================

    location_names = (
        locations_df["Location"]
        .dropna()
        .tolist()
    )

    formatted_locations = "\n".join(
        [f"- {loc}" for loc in location_names]
    )

    # ======================================
    # PROMPT
    # ======================================

    prompt = f"""
You are an intelligent travel NLP parser.

Your task is to extract travel-related
information from the user request.

AVAILABLE LOCATIONS:
{formatted_locations}

USER REQUEST:
{user_input}

IMPORTANT RULES:

1. ONLY use locations from
the AVAILABLE LOCATIONS list.

2. Detect semantic intents such as:
- lunch
- dinner
- breakfast
- sightseeing
- night attractions

3. Detect ordering constraints such as:
- first
- last
- before
- after

4. If user mentions:
- lunch → add Maxwell Food Centre
- dinner → add Satay Street @ Lau Pa Sat

5. Preserve logical travel order
when possible.

6. Return ONLY valid JSON.

REQUIRED JSON FORMAT:

{{
    "locations": [],
    "transport": "",
    "time_preference": "",
    "intent": [],
    "order_constraints": {{}}
}}
"""

    # ======================================
    # GENERATE RESPONSE
    # ======================================

    response = llm.invoke(prompt)

    content = response.content.strip()

    # ======================================
    # REMOVE MARKDOWN
    # ======================================

    content = content.replace(
        "```json",
        ""
    )

    content = content.replace(
        "```",
        ""
    )

    content = content.strip()

    # ======================================
    # PARSE JSON
    # ======================================

    try:

        data = json.loads(content)

        # ==================================
        # VALIDATE STRUCTURE
        # ==================================

        if "locations" not in data:
            data["locations"] = []

        if "transport" not in data:
            data["transport"] = ""

        if "time_preference" not in data:
            data["time_preference"] = ""

        if "intent" not in data:
            data["intent"] = []

        if "order_constraints" not in data:
            data["order_constraints"] = {}
        # ==================================
        # REMOVE DUPLICATES
        # ==================================

        unique_locations = []

        for loc in data["locations"]:

            if loc not in unique_locations:
                unique_locations.append(loc)

        data["locations"] = unique_locations

        return data

    # ======================================
    # ERROR HANDLING
    # ======================================

    except Exception as e:

        print("\nJSON parsing failed")

        print(e)

        print("\nRaw LLM Output:")

        print(content)

        return {
            "locations": [],
            "transport": "",
            "time_preference": "",
            "intent": [],
            "order_constraints": {}
        }