import networkx as nx


def find_best_route(G, source, destination):

    path = nx.shortest_path(
        G,
        source=source,
        target=destination,
        weight="time"
    )

    total_time = nx.shortest_path_length(
        G,
        source=source,
        target=destination,
        weight="time"
    )

    return path, total_time