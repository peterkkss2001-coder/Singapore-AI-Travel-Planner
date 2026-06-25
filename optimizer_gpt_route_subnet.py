import json

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

from subnet_generator import (
    generate_route_subnets
)

load_dotenv()

llm = ChatOpenAI(
    model="gpt-5.5",
    temperature=0.2
)


def optimize_route_gpt_subnet(
    locations_list,
    locations,
    G,
    current_time,
    selected_transport,
    order_constraints
):

    # ==========================================
    # GENERATE ROUTE SUBNETS
    # ==========================================

    candidate_routes = (
        generate_route_subnets(
            locations_list,
            order_constraints
        )
    )

    # ==========================================
    # BUILD LOCATION INFO
    # ==========================================

    location_info = []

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

    # ==========================================
    # BUILD SUBNET DESCRIPTIONS
    # ==========================================

    subnet_text = ""

    for i, route in enumerate(
        candidate_routes,
        start=1
    ):

        subnet_text += (
            f"\nSN{i}\n"
        )

        subnet_text += (
            " -> ".join(route)
        )

        subnet_text += "\n"

    # ==========================================
    # GPT PROMPT
    # ==========================================

    prompt = f"""
    You are an advanced travel route evaluator.

    Current Time:
    {current_time.strftime("%I:%M %p")}

    Preferred Transport:
    {selected_transport}

    User Requested Locations:
    {locations_list}

    Order Constraints:
    {order_constraints}

    Location Information:
    {json.dumps(location_info, indent=2)}

    NRM Relationships:

    {json.dumps(graph_info, indent=2)}  

    Candidate Route Subnets:

    {subnet_text}

    TASK

    Evaluate all candidate route subnets and select the best overall itinerary.

    Optimization Priority Order:

    1. Feasibility

    * Attractions must be visitable within operating hours.
    * Reorder locations before considering removal.

    2. User Constraints

    * Respect FIRST and LAST location requirements whenever possible.
    * If a constraint is impossible, explain why.

    3. Experience Quality

    * Consider whether attractions are more suitable at specific times of day.
    * Examples:

        * Spectra should preferably be scheduled during show hours.
        * Supertree Grove should preferably be scheduled during Garden Rhapsody light show periods.
        * Merlion is generally better during sunset or evening.
        * Maxwell Food Centre is generally better during lunch.
        * Satay Street @ Lau Pa Sat is generally better during dinner/evening.
        * Sentosa is generally better during daylight hours.
    * Do not sacrifice feasibility solely to satisfy these preferences.

    4. Travel Efficiency

    * Minimize overall travel time.
    * Minimize unnecessary movement between locations.
    * Prefer subnet routes with less backtracking.

    5. Visit Quality

    * Ensure sufficient visit duration.
    * Avoid excessively rushed schedules.

    Transport Selection:

    * If the user specifies MRT or Driving, use that method.
    * If the user does not specify a transport method:

    * Determine the most practical transport mode.
    * Explain the decision in the reasoning field.

    Location Removal Rules:

    * Do NOT remove a location simply because it is closed at the current arrival time.
    * Attempt reordering first.
    * Remove a location ONLY if no feasible schedule exists.
    * Every removed location must include a reason.

    Reasoning Requirements:

    Provide concise decision-making explanations.

    Examples:

    * Why a subnet was selected.
    * Why a route was reordered.
    * Why a transport method was selected.
    * Why a location was removed.
    * Why a location was scheduled at a particular time.

    Use short bullet-style statements.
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

    # ==========================================
    # GPT CALL
    # ==========================================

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
            and isinstance(
                full_itinerary[0],
                dict
            )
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
            "\nGPT Subnet Optimization Failed"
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
                "Subnet optimization failed."
            ],

            "chosen_transport": selected_transport
        }