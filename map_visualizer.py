import folium
import webbrowser
import os

# =====================================================
# OUTPUT FOLDER
# =====================================================

BASE_DIR = os.path.dirname(
    os.path.abspath(__file__)
)

def get_output_folder(report_folder):

    output_dir = os.path.join(
        BASE_DIR,
        "output",
        report_folder
    )

    os.makedirs(
        output_dir,
        exist_ok=True
    )

    return output_dir


ICON_MAP = {

    "Food":
    ("red", "utensils"),

    "Attraction":
    ("blue", "landmark"),

    "Temple":
    ("green", "dharmachakra"),

}


def show_available_locations_map(
    locations_df,
    report_folder
):
    singapore_center = [
        1.2868,
        103.8545
    ]

    m = folium.Map(
        location=singapore_center,
        zoom_start=13,
        tiles="CartoDB Voyager"
    )
    
    
        
    for _, row in locations_df.iterrows():
        
        popup_text = f"""
        <div style="
        width:180px;
        font-size:14px;
        line-height:1.4;
        ">

        <b>{row['Location']}</b>

        <hr style="margin:5px 0;">

        <b>Type:</b> {row['Type']}<br>

        <b>Hours:</b>
        {row['Open']} - {row['Close']}<br>

        <b>Visit:</b>
        {row['VisitDuration']} min

        </div>
        """
        
        location_type = row["Type"]

        color = "blue"
        icon = "info-sign"

        if location_type in ICON_MAP:
            color, icon = ICON_MAP[location_type]

        folium.Marker(

            [
                row["Latitude"],
                row["Longitude"]
            ],

            popup=popup_text,

            icon=folium.Icon(

                color=color,

                icon=icon,

                prefix="fa"

            )

        ).add_to(m)

    output_dir = get_output_folder(
        report_folder
    )

    filename = os.path.join(
        output_dir,
        "available_locations_map.html"
    )

    m.save(filename)

    webbrowser.open(
        "file://" +
        os.path.abspath(filename)
    )


def show_optimized_route_map(
    completed_route,
    locations_df,
    gpt_itinerary,
    report_folder
):
    
    singapore_center = [
        1.2868,
        103.8545
    ]

    m = folium.Map(
        location=singapore_center,
        zoom_start=13,
        tiles="CartoDB Voyager"
    )

    route_coords = []

    for i, location in enumerate(
        completed_route,
        start=1
    ):
        
        row = locations_df[
            locations_df["Location"]
            == location
        ]

        if row.empty:
            continue

        lat = row.iloc[0]["Latitude"]

        lon = row.iloc[0]["Longitude"]

        route_coords.append(
            [lat, lon]
        )

        arrival = ""

        visit_duration = ""

        for stop in gpt_itinerary:

            if (
                stop.get("location")
                == location
            ):

                arrival = stop.get(
                    "arrival_time",
                    ""
                )

                visit_duration = stop.get(
                    "visit_duration_min",
                    ""
                )

                break
        
        location_type = row.iloc[0]["Type"]

        


        color = "blue"
        icon = "info-sign"

        if location_type in ICON_MAP:
            color, icon = ICON_MAP[location_type]

        popup_html = f"""
        <div style="
        width:170px;
        font-size:14px;
        line-height:1.3;
        ">

        <b>{i}. {location}</b>

        <hr style="margin:5px 0;">

        Arrival: {arrival}<br>

        Visit: {visit_duration} min

        </div>
        """

        if i == 1:

            border_color = "#2e7d32"

        elif i == len(completed_route):

            border_color = "#c62828"

        else:

            border_color = "#1565C0"

        folium.Marker(

            [lat, lon],

            popup=folium.Popup(
                popup_html,
                max_width=180
            ),

            icon=folium.DivIcon(
                html=f"""
                <div style="
                background-color:white;
                border:2px solid {border_color};
                border-radius:50%;
                width:28px;
                height:28px;
                text-align:center;
                line-height:24px;
                font-size:12px;
                font-weight:bold;
                box-shadow:0 1px 3px rgba(0,0,0,0.3);
                ">
                {i}
                </div>
                """
            )

        ).add_to(m)

            
    folium.PolyLine(

        route_coords,
        color="#1565C0",
        weight=5,
        opacity=0.8

    ).add_to(m)

    m.fit_bounds(route_coords)

    output_dir = get_output_folder(
        report_folder
    )
        
    filename = os.path.join(
        output_dir,
        "optimized_route_map.html"
    )

    m.save(filename)

    webbrowser.open(
        "file://" +
        os.path.abspath(filename)
    )