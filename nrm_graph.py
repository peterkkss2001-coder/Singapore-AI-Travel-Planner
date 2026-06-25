import networkx as nx
import pandas as pd


def build_graph(travel_edges):

    G = nx.Graph()

    for _, row in travel_edges.iterrows():

        source = row["From"]

        destination = row["To"]

        distance = row["Distance_km"]

        mrt_time = row["MRT_min"]

        driving_time = row["Driving_min"]

        # ==========================================
        # AVAILABLE METHODS
        # ==========================================

        available_methods = []

        if pd.notna(mrt_time):

            available_methods.append(
                "MRT"
            )

        if pd.notna(driving_time):

            available_methods.append(
                "Driving"
            )

        # ==========================================
        # ADD EDGE
        # ==========================================

        G.add_edge(

            source,
            destination,

            distance=distance,

            mrt_time=mrt_time,

            driving_time=driving_time,

            available_methods=available_methods
        )

    return G