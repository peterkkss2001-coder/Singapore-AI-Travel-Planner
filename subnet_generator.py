from itertools import permutations


# =====================================================
# AREA SUBNETS
# =====================================================

def get_area_subnets():

    return {

        "CBD": [
            "Merlion",
            "Satay Street @ Lau Pa Sat",
            "Maxwell Food Centre",
            "Buddha Tooth Relic Temple"
        ],

        "Marina Bay": [
            "Spectra",
            "Supertree Grove"
        ],

        "Sentosa": [
            "Sentosa"
        ]
    }


# =====================================================
# ROUTE SUBNET GENERATOR
# =====================================================

def generate_route_subnets(
    locations_list,
    order_constraints
):

    candidate_routes = []

    first_location = None
    last_location = None

    # ==========================================
    # EXTRACT CONSTRAINTS
    # ==========================================

    if "first" in order_constraints:

        first_value = (
            order_constraints["first"]
        )

        if isinstance(
            first_value,
            list
        ):

            if len(first_value) > 0:

                first_location = (
                    first_value[0]
                )

        elif isinstance(
            first_value,
            str
        ):

            first_location = (
                first_value
            )

        if "last" in order_constraints:

            last_value = (
                order_constraints["last"]
            )

            if isinstance(
                last_value,
                list
            ):

                if len(last_value) > 0:

                    last_location = (
                        last_value[0]
                    )

            elif isinstance(
                last_value,
                str
            ):

                last_location = (
                    last_value
                )

    # ==========================================
    # REMOVE CONSTRAINED LOCATIONS
    # ==========================================

    middle_locations = locations_list.copy()

    if (
        first_location
        and first_location in middle_locations
    ):
        middle_locations.remove(
            first_location
        )

    if (
        last_location
        and last_location in middle_locations
    ):
        middle_locations.remove(
            last_location
        )

    # ==========================================
    # GENERATE ALL POSSIBLE ROUTES
    # ==========================================

    all_routes = permutations(
        middle_locations
    )

    for route in all_routes:

        route = list(route)

        if first_location:

            route.insert(
                0,
                first_location
            )

        if last_location:

            route.append(
                last_location
            )

        candidate_routes.append(
            route
        )

    # ==========================================
    # LIMIT ROUTE EXPLOSION
    # ==========================================

    MAX_SUBNETS = 20

    candidate_routes = (
        candidate_routes[:MAX_SUBNETS]
    )

    return candidate_routes

