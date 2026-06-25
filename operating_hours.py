from datetime import datetime

def format_time(time_str):

    return datetime.strptime(
        time_str,
        "%H:%M"
    ).strftime("%I:%M %p")

def get_operating_hours(route, locations_df):

    results = []

    for location in route:

        row = locations_df[
            locations_df["Location"] == location
        ]

        if row.empty:
            continue

        opening = row.iloc[0]["Open"]
        closing = row.iloc[0]["Close"]

        if opening == "00:00" and closing == "23:59":
            operating_hours = "Open 24 Hours"
        else:
            formatted_open = format_time(opening)
            formatted_close = format_time(closing)

            operating_hours = (
                f"Open from "
                f"{formatted_open} "
                f"to "
                f"{formatted_close}"
            )

        results.append({
            "location": location,
            "operating_hours": operating_hours,
            "status": "Valid"
        })

    return results