def format_duration(minutes):

    hours = int(minutes // 60)
    mins = int(minutes % 60)

    if hours > 0:
        return f"{hours} hr {mins} min"

    return f"{mins} min"


def generate_prompt(
    route,
    total_time,
    constraints,
    selected_transport,
    preferred_transport,
    total_mrt_time,
    total_driving_time
):

    # ==========================================
    # FORMAT CONSTRAINTS
    # ==========================================

    formatted_constraints = ""

    for item in constraints:

        formatted_constraints += (
            f"- {item['location']} : "
            f"{item['operating_hours']}\n"
        )

    # ==========================================
    # FORMAT ROUTE
    # ==========================================

    formatted_route = " → ".join(route)

    # ==========================================
    # FORMAT DURATION
    # ==========================================

    formatted_duration = format_duration(
        total_time
    )

    # ==========================================
    # PROMPT
    # ==========================================

    prompt = f"""
    You are an intelligent Singapore travel planner.

    The following route has already been optimized.

    DO NOT change the route order.

    Analyze ONLY the provided route.

    Optimized Route:
    {formatted_route}

    Transport Statistics:

    Estimated MRT Time:
    {total_mrt_time} min

    Estimated Driving Time:
    {total_driving_time} min

    Total Estimated Travel Duration
    (MRT/Walking Combined):
    {formatted_duration}

    Constraint Information:
    {formatted_constraints}

    Selected Transport:
    {selected_transport}

    User Preferred Transport:
    {preferred_transport}

    Provide a simple explanation of the itinerary.

    Focus on:

    1. Why the attractions are visited in this order.
    2. Important timing considerations.
    3. Why the selected transport is suitable.
    4. Any important limitations that affected the itinerary.

    Requirements:

    - Use short bullet points.
    - Maximum 8 bullet points.
    - Maximum 1 sentence per bullet.
    - Use plain everyday English.
    - Write for tourists and members of the public.
    - Use simple and commonly understood words.
    - Assume the reader has no technical background.
    - Write as if explaining the itinerary to a tourist.
    - Use simple words that are commonly understood.
    - Avoid abbreviations unless they are widely known (e.g., MRT).
    - If mentioning MRT, explain it as Singapore's train system when appropriate.

    Examples of preferred wording:

    Use:
    - close together
    - easier to reach
    - less travel time
    - possible to walk
    - evening visit
    - lunch time
    - dinner time
    - show time
    - opening hours

    Avoid:
    - optimization
    - efficiency
    - feasibility
    - constraints
    - transport mode
    - route decomposition
    - subnet
    - graph
    - algorithm
    - NRM
    - leg
    - node
    - edge
    - NaN
    - data model
    - routing logic
    - travel matrix

    Do not write long paragraphs.

    Do not use technical terminology.

    If the user selected a transport method,
    briefly acknowledge that choice.

    If the transport method was automatically selected,
    briefly explain why it was chosen.

    Do NOT repeat itinerary details.

    If the user explicitly selected a transport method,
    briefly acknowledge that choice.

    If the transport method was automatically selected,
    explain why it was chosen based on travel efficiency.
    """

    return prompt