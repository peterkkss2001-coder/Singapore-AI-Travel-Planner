import pandas as pd
import os
from datetime import datetime


def export_itinerary_report(
    itinerary,
    filename="itinerary",
    report_folder="travel_reports",
    chosen_transport="Unknown",
    total_visit_time=0,
    total_travel_time=0,
    total_trip_duration=0,
    reasoning=None,
    removed_locations=None,
    ai_response="",
    optimizer_type="GPT"
):

    if reasoning is None:
        reasoning = []

    if removed_locations is None:
        removed_locations = []

    # ==========================================
    # Create itinerary dataframe
    # ==========================================

    rows = []

    for i, stop in enumerate(itinerary, start=1):

        rows.append({

            "Stop": i,

            "Location":
                stop.get("location"),

            "Arrival Time":
                stop.get("arrival_time"),

            "Departure Time":
                (
                    stop.get("depart_time")
                    or stop.get("visit_end")
                ),

            "Travel Time (min)":
                (
                    stop.get(
                        "travel_from_previous_minutes"
                    )
                    or stop.get(
                        "travel_from_prev_minutes"
                    )
                    or 0
                ),

            "Visit Duration (min)":
                (
                    stop.get(
                        "visit_duration_min"
                    )
                    or stop.get(
                        "visit_duration_minutes"
                    )
                    or 0
                ),

            "Notes":
                stop.get(
                    "notes",
                    ""
                )
        })

    itinerary_df = pd.DataFrame(rows)

    # ==========================================
    # Create output folder
    # ==========================================

    BASE_DIR = os.path.dirname(
        os.path.abspath(__file__)
    )

    OUTPUT_DIR = os.path.join(
        BASE_DIR,
        "output",
        report_folder
    )

    os.makedirs(
        OUTPUT_DIR,
        exist_ok=True
    )

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )

    # ==========================================
    # File names
    # ==========================================

    csv_file = os.path.join(
        OUTPUT_DIR,
        f"{filename}_{timestamp}.csv"
    )

    excel_file = os.path.join(
        OUTPUT_DIR,
        f"{filename}_{timestamp}.xlsx"
    )

    # ==========================================
    # Save CSV
    # ==========================================

    itinerary_df.to_csv(
        csv_file,
        index=False
    )

    # ==========================================
    # Sheet 2
    # Trip Statistics
    # ==========================================

    statistics_df = pd.DataFrame({

        "Metric": [

            "Transport Mode",

            "Total Visit Time",

            "Total Travel Time",

            "Total Trip Duration"

        ],

        "Value": [

            chosen_transport,

            f"{total_visit_time} min",

            f"{total_travel_time} min",

            f"{total_trip_duration} min"

        ]
    })

    # ==========================================
    # Sheet 3
    # AI Decision Summary
    # ==========================================

    reasoning_df = pd.DataFrame({

        "AI Decision Summary":

            reasoning
            if reasoning
            else ["No reasoning available"]

    })

    # ==========================================
    # Sheet 4
    # Removed Locations
    # ==========================================

    removed_rows = []

    for item in removed_locations:

        if isinstance(item, dict):

            removed_rows.append({

                "Location":
                    item.get(
                        "location",
                        ""
                    ),

                "Reason":
                    item.get(
                        "reason",
                        ""
                    )

            })

        else:

            removed_rows.append({

                "Location":
                    str(item),

                "Reason":
                    ""

            })

    if not removed_rows:

        removed_rows.append({

            "Location":
                "None",

            "Reason":
                "No locations removed"

        })

    removed_df = pd.DataFrame(
        removed_rows
    )

    # ==========================================
    # Sheet 5
    # AI Response
    # ==========================================

    ai_response_lines = []

    for line in ai_response.splitlines():

        line = line.strip()

        if line:

            ai_response_lines.append(line)

    if not ai_response_lines:

        ai_response_lines.append(
            "No AI response available"
        )

    ai_response_df = pd.DataFrame({

        "AI Response":
            ai_response_lines

    })

    # ==========================================
    # Create Excel Workbook
    # ==========================================

    with pd.ExcelWriter(
        excel_file,
        engine="openpyxl"
    ) as writer:

        itinerary_df.to_excel(
            writer,
            sheet_name="Itinerary",
            index=False
        )

        statistics_df.to_excel(
            writer,
            sheet_name="Trip Statistics",
            index=False
        )

        removed_df.to_excel(
            writer,
            sheet_name="Removed Locations",
            index=False
        )

        if optimizer_type == "GPT":

            reasoning_df.to_excel(
                writer,
                sheet_name="AI Decision Summary",
                index=False
            )

            ai_response_df.to_excel(
                writer,
                sheet_name="AI Response",
                index=False
            )

    print(
        f"\nCSV saved:\n{csv_file}"
    )

    print(
        f"\nTravel Report saved:\n{excel_file}"
    )

    return {

        "csv_file":
            csv_file,

        "excel_file":
            excel_file
    }