import os

print("\nCurrent Working Directory:")
print(os.getcwd())
import pandas as pd
from datetime import datetime, timedelta

from map_visualizer import (
    show_available_locations_map,
    show_optimized_route_map
)

from optimizer_gpt_area import (
    optimize_route_gpt
)
from optimizer_gpt_route_subnet import (
    optimize_route_gpt_subnet
)

from optimizer_dijkstra import (
    optimize_route_dijkstra
)

from load_data import (
    load_locations,
    load_travel_edges,
)

from subnet_generator import (
    get_area_subnets
)

from nlp_parser import extract_travel_info
from nrm_graph import build_graph
from operating_hours import get_operating_hours
from prompt_generator import generate_prompt
from ai_explainer import generate_ai_response

from csv_exporter import (
    export_itinerary_report
)


# =====================================================
# USER START TIME
# =====================================================

start_time_input = input(
    "\nEnter trip start time (HH:MM AM/PM): "
)

current_time = datetime.strptime(
    start_time_input,
    "%I:%M %p"
)

print("\nTrip Start Time:")

print(
    current_time.strftime("%I:%M %p")
)

# =====================================================
# LOAD DATASETS
# =====================================================

locations = load_locations()

travel_edges = load_travel_edges()

print("Datasets Loaded Successfully")


subnets = get_area_subnets()
# =====================================================
# BUILD NRM GRAPH
# =====================================================

G = build_graph(travel_edges)

print("\nNRM Graph Built Successfully")

print(
    "\nSelect Optimization Method:"
)


print(
    "1. GPT-NRM Area Optimizer"
)

print(
    "2. GPT-NRM Route Subnet Optimizer"
)

print(
    "3. Dijkstra Optimizer"
)

optimizer_choice = input(
    "\nSelection: "
)

# =====================================================
# REPORT OUTPUT FOLDER
# =====================================================

if optimizer_choice == "1":

    report_folder = "area_reports"

    optimizer_type = "GPT"

elif optimizer_choice == "2":

    report_folder = "subnet_reports"

    optimizer_type = "GPT"

else:

    report_folder = "dijkstra_reports"

    optimizer_type = "DIJKSTRA"


# =====================================================
# USER INPUT (NLP)
# =====================================================

user_input = input(
    "\nEnter your travel request: "
)

travel_info = extract_travel_info(
    user_input,
    locations
)

print("\nExtracted Travel Information:")

# =====================================================
# EXTRACT LOCATIONS
# =====================================================

locations_list = travel_info["locations"]



preferred_transport = travel_info.get(
    "transport",
    ""
)

order_constraints = travel_info.get(
    "order_constraints",
    {}
)

if not isinstance(order_constraints, dict):
    order_constraints = {}
removed_locations = []

print("\nRequested Locations:")
print(locations_list)


# =====================================================
# FINAL REQUESTED LOCATIONS
# (Returned directly from NLP parser)
# =====================================================

print(
    "\nFinal Requested Locations:"
)

print(
    locations_list
)


# =====================================================
# TRANSPORT STRATEGY
# =====================================================

selected_transport = ""

total_mrt_time = 0

total_driving_time = 0

# ==========================================
# USER SELECTED TRANSPORT
# ==========================================

if preferred_transport:

    selected_transport = (
        preferred_transport.strip()
    )

    if selected_transport.lower() in [
        "train",
        "mrt",
        "subway",
        "metro"
    ]:
        selected_transport = "MRT"

    elif selected_transport.lower() in [
        "car",
        "driving",
        "drive"
    ]:
        selected_transport = "Driving"



# ==========================================
# AUTO TRANSPORT OPTIMIZATION
#
# Compare only locations requested
# by the user.
# ==========================================

else:

    requested_locations = set(
        locations_list
    )

    edge_count = 0

    for _, row in travel_edges.iterrows():

        source = row["From"]

        destination = row["To"]

        # Only consider edges between
        # requested locations.

        if (

            source in requested_locations

            and

            destination in requested_locations

        ):

            mrt_time = row["MRT_min"]

            driving_time = row["Driving_min"]

            if pd.notna(mrt_time):

                total_mrt_time += mrt_time

            if pd.notna(driving_time):

                total_driving_time += driving_time

            edge_count += 1

    # Fallback if no matching edges found.

    if edge_count == 0:

        selected_transport = "Driving"

    elif total_mrt_time < total_driving_time:

        selected_transport = "MRT"

    else:

        selected_transport = "Driving"

print(
    "\nSelected Travel Method:"
)

print(
    selected_transport
)

if optimizer_choice == "1":

    print(
        "\nUsing GPT NRM Optimizer..."
    )

    result = optimize_route_gpt(
        locations_list,
        locations,
        G,
        current_time,
        selected_transport,
        order_constraints
    )

elif optimizer_choice == "2":

    print(
        "\nUsing GPT Subnet Optimizer..."
    )

    result = optimize_route_gpt_subnet(
        locations_list,
        locations,
        G,
        current_time,
        selected_transport,
        order_constraints
    )

elif optimizer_choice == "3":

    print(
        "\nUsing Dijkstra Optimizer..."
    )

    result = optimize_route_dijkstra(
        locations_list,
        locations,
        G,
        current_time,
        selected_transport,
        order_constraints
    )


else:

    print(
        "\nInvalid selection."
    )
    exit()

chosen_transport = result.get(
    "chosen_transport",
    selected_transport
)

completed_route = result["route"]


total_visit_time = result.get(
    "total_visit_time",
    0
)

total_travel_time = result.get(
    "total_travel_time",
    0
)

total_trip_duration = result.get(
    "total_trip_duration",
    0
)

removed_locations = result["removed"]

reasoning = result.get(
    "reasoning",
    []
)

gpt_itinerary = result.get(
    "itinerary",
    []
)

print("Stops:", len(gpt_itinerary))

# =====================================================
# FINAL RESULTS
# =====================================================

print("\nFinal Optimized Route:")

print(completed_route)

if gpt_itinerary:

    print(
        "\nDetailed GPT Schedule:"
    )

    for stop in gpt_itinerary:

        print(
            f"\n{stop.get('location', 'Unknown')}"
        )

        if "arrival_time" in stop:

            print(
                f"Arrival Time: "
                f"{stop['arrival_time']}"
            )

        travel_time = (
            stop.get(
                "mrt_travel_from_previous_min"
            )
            or stop.get(
                "travel_from_previous_minutes"
            )
            or stop.get(
                "travel_time"
            )
            or 0
        )

        print(
            f"Travel Time: "
            f"{travel_time} min"
        )

        if "visit_duration_min" in stop:

            print(
                f"Visit Duration: "
                f"{stop['visit_duration_min']} min"
            )

        if "depart_time" in stop:

            print(
                f"Departure Time: "
                f"{stop['depart_time']}"
            )

        if "notes" in stop:

            print(
                f"Notes: "
                f"{stop['notes']}"
            )

formatted_route = (
    " -> ".join(completed_route)
)


print("\nOptimized Route Overview:")

print(formatted_route)

print(
    "\nTotal Visit Time:"
)

print(
    f"{total_visit_time} min"
)

print(
    "\nTotal Travel Time:"
)

print(
    f"{total_travel_time} min"
)

print(
    "\nTotal Estimated Trip Duration:"
)

hours = total_trip_duration // 60
minutes = total_trip_duration % 60

print(
    f"{hours} hr {minutes} min"
)

if reasoning:

    print(
        "\nGPT Optimization Reasoning:"
    )

    for item in reasoning:

        print(
            f"- {item}"
        )
        
# =====================================================
# REMOVED LOCATIONS
# =====================================================


if removed_locations:

    print("\nRemoved Locations:")

    for item in removed_locations:

        if isinstance(item, dict):

            print(
                f"{item.get('location', 'Unknown')} "
                f"-> "
                f"{item.get('reason', 'No reason provided')}"
            )
        
        else:

            print(f"{item}")


# =====================================================
# ITERATIVE TIME UPDATE
# =====================================================

estimated_time = current_time

print("\nEstimated Schedule:")

for i, location in enumerate(completed_route):

    row = locations[
        locations["Location"] == location
    ]

    if row.empty:
        continue

    visit_duration = int(
        row.iloc[0]["VisitDuration"]
    )

    location_type = row.iloc[0]["Type"]

    open_time = row.iloc[0]["Open"]

    close_time = row.iloc[0]["Close"]

    print(
        f"\n{location}"
    )

    print(
        f"Type: {location_type}"
    )

    print(
        f"Operating Hours: "
        f"{open_time} - {close_time}"
    )

    # =========================================
    # EXPLAIN ORDERING
    # =========================================

    is_user_ordered = False

    if "last" in order_constraints:

        if location in order_constraints["last"]:

            is_user_ordered = True

    if is_user_ordered:

        print(
            "Reason: "
            "Placed based on user requested order."
        )

    elif location_type == "Food":

        print(
            "Reason: "
            "Scheduled according to meal timing."
        )

    elif open_time >= "18:00":

        print(
            "Reason: "
            "Scheduled later due to evening attraction hours."
        )

    else:

        print(
            "Reason: "
            "Scheduled based on travel efficiency "
            "and operating hours."
        )

    # =========================================
    # ARRIVAL / VISIT / DEPARTURE
    # =========================================

    arrival_time = estimated_time

    print(
        f"Arrival Time: "
        f"{arrival_time.strftime('%I:%M %p')}"
    )

    print(
        f"Visit Duration: "
        f"{visit_duration} min"
    )

    estimated_time += timedelta(
        minutes=visit_duration
    )

    departure_time = estimated_time

    print(
        f"Departure Time: "
        f"{departure_time.strftime('%I:%M %p')}"
    )

    if i < len(completed_route) - 1:

        next_location = completed_route[i + 1]

        edge = G.get_edge_data(
            location,
            next_location
        )

        if edge:

            if chosen_transport == "MRT":

                travel_minutes = edge["mrt_time"]

                method = "MRT"

            else:

                travel_minutes = edge["driving_time"]

                method = "Driving"

            if pd.notna(travel_minutes):

                print(
                    f"Travel to {next_location}: "
                    f"{int(travel_minutes)} min "
                    f"via {method}"
                )

                estimated_time += timedelta(
                    minutes=int(travel_minutes)
                )

# =====================================================
# OPERATING HOURS CHECKING
# =====================================================
operating_hours = get_operating_hours(
    completed_route,
    locations
)

print("\nOperating Hours:")

for item in operating_hours:

    print(
        f"{item['location']} -> "
        f"{item['operating_hours']}"
    )
    
# =====================================================
# DETECT SUBNET MEMBERSHIP
# =====================================================

print("\nSubnet Membership:")

for location in completed_route:

    for subnet_name, subnet_locations in subnets.items():

        if location in subnet_locations:

            print(
                f"{location} -> {subnet_name}"
            )


# =====================================================
# GENERATE AI OVERVIEW
# =====================================================

if optimizer_choice != "3":

    prompt = generate_prompt(
        completed_route,
        total_trip_duration,
        operating_hours,
        chosen_transport,
        preferred_transport,
        total_mrt_time,
        total_driving_time
    )

    print("\nPrompt Generated")

    ai_response = generate_ai_response(
        prompt
    )

    print("\nAI Overview:")

    print(ai_response)

else:

    ai_response = (
        "Rule-based Dijkstra scheduler generated the itinerary using travel times, operating hours, visit duration, and route feasibility checks."
    )


# =====================================================
# SAVE MAPS
# =====================================================

show_available_locations_map(
    locations,
    report_folder
)

show_optimized_route_map(
    completed_route,
    locations,
    gpt_itinerary,
    report_folder
)


# =====================================================
# EXPORT REPORT
# =====================================================

report_files = export_itinerary_report(

    itinerary=result["itinerary"],

    report_folder=report_folder,

    chosen_transport=chosen_transport,

    total_visit_time=total_visit_time,

    total_travel_time=total_travel_time,

    total_trip_duration=total_trip_duration,

    reasoning=reasoning,

    removed_locations=removed_locations,

    ai_response=ai_response,

    optimizer_type=optimizer_type
)

print("\nCSV Exported:")
print(report_files["csv_file"])

print("\nExcel Report Exported:")
print(report_files["excel_file"])