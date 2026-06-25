import networkx as nx

from datetime import (
    datetime,
    timedelta
)


def optimize_route_dijkstra(
    locations_list,
    locations,
    graph,
    current_time,
    selected_transport,
    order_constraints
):

    if len(locations_list) <= 1:

        return {

            "route": locations_list,

            "itinerary": [],

            "removed": [],

            "reasoning": [
                "Insufficient locations for optimization."
            ],

            "chosen_transport":
            selected_transport,

            "total_visit_time": 0,

            "total_travel_time": 0,

            "total_trip_duration": 0
        }

    # ==========================================
    # PHASE 1
    # BIDIRECTIONAL DIJKSTRA ROUTE GENERATION
    # ==========================================

    remaining = locations_list.copy()

    route = []

    current = remaining.pop(0)

    route.append(current)

    total_travel_time = 0

    weight_name = (
        "driving_time"
        if selected_transport == "Driving"
        else "mrt_time"
    )

    while remaining:

        best_location = None

        best_cost = float("inf")

        for candidate in remaining:

            try:

                # --------------------------------------------------
                # Bidirectional Dijkstra Search
                # --------------------------------------------------

                cost, _ = nx.bidirectional_dijkstra(

                    graph,

                    current,

                    candidate,

                    weight=weight_name
                )

                if cost < best_cost:

                    best_cost = cost

                    best_location = candidate

            except Exception:

                continue

        if best_location is None:

            break

        route.append(best_location)

        total_travel_time += best_cost

        current = best_location

        remaining.remove(best_location)

    # ==========================================
    # PHASE 2
    # RULE-BASED SCHEDULER
    # ==========================================

    pending = route.copy()

    validated_route = []

    itinerary = []

    removed_locations = []

    reasoning = [

        "Route generated using Bidirectional Dijkstra shortest-path algorithm."
    ]

    estimated_time = current_time

    total_visit_time = 0

    retries = 0

    MAX_RETRIES = len(route)

    while pending and retries < MAX_RETRIES:

        progress = False

        next_round = []

        for location in pending:

            row = locations[
                locations["Location"] == location
            ]

            if row.empty:
                continue

            visit_duration = int(
                row.iloc[0]["VisitDuration"]
            )

            open_str = str(
                row.iloc[0]["Open"]
            )

            close_str = str(
                row.iloc[0]["Close"]
            )

            try:

                open_time = datetime.strptime(
                    open_str,
                    "%H:%M"
                ).time()

                close_time = datetime.strptime(
                    close_str,
                    "%H:%M"
                ).time()

            except Exception:

                open_time = datetime.strptime(
                    "00:00",
                    "%H:%M"
                ).time()

                close_time = datetime.strptime(
                    "23:59",
                    "%H:%M"
                ).time()

            arrival_clock = (
                estimated_time.time()
            )

            if close_time < open_time:

                is_open = (

                    arrival_clock >= open_time

                    or

                    arrival_clock <= close_time

                )

            else:

                is_open = (

                    open_time
                    <= arrival_clock
                    <= close_time

                )

            # --------------------------------------------------
            # Attraction is closed at estimated arrival time.
            # --------------------------------------------------

            if not is_open:

                next_round.append(location)

                continue
            
            # --------------------------------------------------
            # Calculate travel time from previous validated attraction
            # --------------------------------------------------

            travel_minutes = 0

            if validated_route:

                prev = validated_route[-1]

                edge = graph.get_edge_data(
                    prev,
                    location
                )

                if edge:

                    if selected_transport == "Driving":

                        travel_minutes = int(
                            edge.get(
                                "driving_time",
                                0
                            ) or 0
                        )

                    else:

                        travel_minutes = int(
                            edge.get(
                                "mrt_time",
                                0
                            ) or 0
                        )

                    estimated_time += timedelta(
                        minutes=travel_minutes
                    )

                    total_travel_time += (
                        travel_minutes
                    )

            arrival_time = (
                estimated_time.strftime(
                    "%I:%M %p"
                )
            )

            estimated_time += timedelta(
                minutes=visit_duration
            )

            depart_time = (
                estimated_time.strftime(
                    "%I:%M %p"
                )
            )

            validated_route.append(
                location
            )

            total_visit_time += (
                visit_duration
            )

            itinerary.append({

                "location":
                location,

                "arrival_time":
                arrival_time,

                "depart_time":
                depart_time,

                "visit_duration_min":
                visit_duration,

                "travel_from_previous_minutes":
                travel_minutes,

                "travel_mode":
                selected_transport,

                "notes":
                "Scheduled using rule-based Dijkstra planner."
            })

            progress = True

        if progress:

            pending = next_round

        else:

            break

        retries += 1

    # ==========================================
    # REMOVE UNVISITABLE LOCATIONS
    # ==========================================

    for location in pending:

        removed_locations.append({

            "location":
            location,

            "reason":
            "No feasible operating time slot available."
        })

        reasoning.append(

            f"{location} removed because "
            f"no feasible operating time slot was found."

        )

    total_trip_duration = (

        total_visit_time

        +

        total_travel_time

    )

    return {

        "route":
        validated_route,

        "itinerary":
        itinerary,

        "removed":
        removed_locations,

        "reasoning":
        reasoning,

        "chosen_transport":
        selected_transport,

        "total_visit_time":
        total_visit_time,

        "total_travel_time":
        total_travel_time,

        "total_trip_duration":
        total_trip_duration
    }