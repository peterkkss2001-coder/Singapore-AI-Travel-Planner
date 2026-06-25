import json

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from subnet_generator import (
    get_area_subnets
)

# =====================================================

# LOAD ENVIRONMENT VARIABLES

# =====================================================

load_dotenv()

# =====================================================

# GPT MODEL

# =====================================================

llm = ChatOpenAI(
model="gpt-5.5",
temperature=0.2
)

# =====================================================

# GPT NRM ROUTE OPTIMIZER

# =====================================================

def optimize_route_gpt(
locations_list,
locations,
G,
current_time,
selected_transport,
order_constraints
):


    location_info = []

    area_subnets = get_area_subnets()

    # =================================================
    # BUILD LOCATION INFORMATION
    # =================================================

    for location in locations_list:

        row = locations[
            locations["Location"] == location
        ]

        if row.empty:
            continue

        location_info.append({

            "location":
            location,

            "type":
            row.iloc[0]["Type"],

            "open":
            row.iloc[0]["Open"],

            "close":
            row.iloc[0]["Close"],

            "visit_duration":
            int(
                row.iloc[0]["VisitDuration"]
            )
        })


    # =================================================
    # BUILD GRAPH RELATIONSHIPS
    # =================================================

    graph_info = []

    for u, v, data in G.edges(data=True):

        graph_info.append({

            "from": u,

            "to": v,

            "mrt_time":
            data.get("mrt_time"),

            "driving_time":
            data.get("driving_time")
        })

    # =================================================
    # GPT PROMPT
    # =================================================

    prompt = f"""
    You are an advanced Singapore travel route optimization engine.

    Current Time:
    {current_time.strftime("%I:%M %p")}

    Preferred Transport:
    {selected_transport}

    Requested Locations:
    {locations_list}

    Order Constraints:

    Locations listed under "first"
    must appear first if feasible.

    Locations listed under "last"
    must appear last if feasible.

    {order_constraints}

    Location Information:
    {json.dumps(location_info, indent=2)}

    The following Network Relational Model (NRM)
    relationships represent travel links between locations.

    Use them to estimate route efficiency.

    Area Subnet Structure:
    {json.dumps(area_subnets, indent=2)}

    NRM Relationships:
    {json.dumps(graph_info, indent=2)}

    TASK

    Generate the best overall travel itinerary.

    Optimization Priority Order:

    1. Feasibility

    * Attractions must be visited during operating hours.
    * Reorder locations before considering removal.

    2. User Constraints

    * Respect FIRST and LAST location requirements whenever possible.

    3. Experience Quality

    * Schedule attractions at the most suitable time when feasible.
    * Examples:

        * Spectra should be scheduled during show hours.
        * Supertree Grove should be scheduled during Garden Rhapsody light show periods.
        * Merlion is generally better during sunset or evening.
        * Maxwell Food Centre is generally better during lunch.
        * Satay Street @ Lau Pa Sat is generally better during dinner/evening.
        * Sentosa is generally better during daylight hours.
    * Do not force these preferences if they significantly reduce itinerary feasibility.

    4. Travel Efficiency

    * Minimize overall travel time.
    * Prefer locations within the same area subnet when practical.
    * Reduce unnecessary backtracking between subnets.

    5. Visit Quality

    * Ensure sufficient visit duration for each attraction.
    * Avoid rushed itineraries.

    Transport Selection:

    * If the user specifies MRT or Driving, use that method.
    * If the user does not specify a transport method:

    * Compare MRT and Driving travel efficiency.
    * Select the most practical transport mode.
    * Explain the reason in the reasoning field.

    Location Removal Rules:

    * Do NOT remove a location simply because it is closed at the current arrival time.
    * Attempt reordering first.
    * Remove a location ONLY when no feasible schedule exists before closing.
    * Every removed location must include a reason.

    Reasoning Requirements:

    The reasoning field should contain concise decision-making explanations such as:

    * Why locations were reordered.
    * Why a transport method was selected.
    * Why a location was removed.
    * Why a location was scheduled at a specific time.
    * How operating hours influenced the route.

    Limit reasoning to short bullet-point style statements.
    Do not provide tourist advice.
    Do not provide long paragraphs.

    OUTPUT REQUIREMENTS

    Return ONLY valid JSON.
    Return ONLY raw JSON.
    Do NOT use markdown.

        Use exactly this structure:

        {{
            "route": [
                {{
                    "location": "",
                    "arrival_time": "",
                    "depart_time": "",
                    "visit_duration_min": 0,
                    "travel_from_previous_minutes": 0,
                    "travel_mode": "",
                    "notes": ""
                }}
            ],
            "removed_locations": [],
            "reasoning": [],
            "chosen_transport": ""
        }}

    """

    # =================================================
    # GPT CALL
    # =================================================

    response = llm.invoke(prompt)

    content = response.content.strip()

    content = (
        content
        .replace("â€“", "-")
        .replace("â€™", "'")
        .replace("â€œ", '"')
        .replace("â€", '"')
    )

    content = content.replace(
        "```json",
        ""
    )

    content = content.replace(
        "```",
        ""
    )

    content = content.strip()

    # =================================================
    # PARSE JSON
    # =================================================

    try:

        data = json.loads(content)

        full_itinerary = data.get(
            "route",
            []
        )
        
        # ==========================================
        # TRIP STATISTICS
        # ==========================================

        total_visit_time = 0
        total_travel_time = 0

        for stop in full_itinerary:

            if not isinstance(stop, dict):
                continue

            visit_duration = int(
                stop.get(
                    "visit_duration_min",
                    0
                )
            )

            travel_duration = int(
                stop.get(
                    "travel_from_previous_minutes",
                    0
                )
            )

            total_visit_time += visit_duration

            total_travel_time += travel_duration

        total_trip_duration = (
            total_visit_time
            + total_travel_time
        )


        route = full_itinerary

        if (
            len(full_itinerary) > 0
            and isinstance(full_itinerary[0], dict)
        ):

            route = [

                item["location"]

                for item in full_itinerary

                if "location" in item
            ]
        
        removed = data.get(
            "removed_locations",
            []
        )

        reasoning = data.get(
            "reasoning",
            []
        )

        chosen_transport = data.get(
            "chosen_transport",
            selected_transport
        )

        return {

            "route": route,

            "itinerary": full_itinerary,

            "total_visit_time":
            total_visit_time,

            "total_travel_time":
            total_travel_time,

            "total_trip_duration":
            total_trip_duration,

            "removed":
            removed,

            "reasoning":
            reasoning,

            "chosen_transport":
            chosen_transport
        }

    except Exception as e:

        print(
            "\nGPT Route Optimization Failed"
        )

        print(e)

        print(content)

        return {

            "route": locations_list,

            "itinerary": [],

            "total_visit_time": 0,

            "total_travel_time": 0,

            "total_trip_duration": 0,

            "removed": [],

            "reasoning": [
                "GPT optimization failed. Original order returned."
            ],

            "chosen_transport": selected_transport
        }

