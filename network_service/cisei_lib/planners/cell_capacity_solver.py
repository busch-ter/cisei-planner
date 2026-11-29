
"""Capacitated and redundant direct cell association solver."""

from math import isfinite
from collections import Counter

import networkx as nx


def solve_cell_capacity(
    usable,
    gateways,
    *,
    gateway_capacity,
    redundancy,
):
    """
    usable:
        meter_site_id -> gateway_site_id ->
        (metric, source_node_id, destination_node_id)

    gateways:
        Physical gateway site identifiers.

    Optimization priorities:
        1. Maximize served meters.
        2. Maximize additional associations.
        3. Minimize total RF metric.

    Capacity is shared by primary and secondary associations.
    """

    if (
        type(gateway_capacity) is not int
        or gateway_capacity < 1
    ):
        raise ValueError(
            "gateway_capacity must be a positive integer"
        )

    if type(redundancy) is not int or redundancy < 1:
        raise ValueError(
            "redundancy must be a positive integer"
        )

    meters = sorted(usable)
    gateways = sorted(set(gateways))
    gateway_set = set(gateways)

    # Integer costs avoid floating-point issues in network_simplex.
    scale = 1_000_000
    options = {}

    for meter in meters:
        for gateway, record in usable[meter].items():
            if gateway not in gateway_set:
                continue

            metric, src, dst = record
            metric = float(metric)

            if not isfinite(metric) or metric < 0:
                continue

            options[meter, gateway] = (
                metric,
                src,
                dst,
                round(metric * scale),
            )

    total_slots = len(meters) * redundancy

    max_cost = max(
        (record[3] for record in options.values()),
        default=0,
    )

    # Lexicographic objective encoded as integer penalties.
    secondary_reward = total_slots * max_cost + 1

    primary_reward = (
        total_slots * secondary_reward
        + total_slots * max_cost
        + 1
    )

    graph = nx.DiGraph()

    source = ("source",)
    sink = ("sink",)

    graph.add_node(source, demand=-total_slots)
    graph.add_node(sink, demand=total_slots)

    # Unused capacity can flow directly to the sink.
    graph.add_edge(
        source,
        sink,
        capacity=total_slots,
        weight=0,
    )

    for gateway in gateways:
        graph.add_edge(
            source,
            ("gateway", gateway),
            capacity=gateway_capacity,
            weight=0,
        )

    for meter in meters:
        meter_node = ("meter", meter)
        primary_node = ("primary", meter)

        graph.add_edge(
            meter_node,
            primary_node,
            capacity=1,
            weight=-primary_reward,
        )

        graph.add_edge(
            primary_node,
            sink,
            capacity=1,
            weight=0,
        )

        if redundancy > 1:
            secondary_node = ("secondary", meter)

            graph.add_edge(
                meter_node,
                secondary_node,
                capacity=redundancy - 1,
                weight=-secondary_reward,
            )

            graph.add_edge(
                secondary_node,
                sink,
                capacity=redundancy - 1,
                weight=0,
            )

    for (meter, gateway), record in sorted(options.items()):
        graph.add_edge(
            ("gateway", gateway),
            ("meter", meter),
            capacity=1,
            weight=record[3],
        )

    _, flow = nx.network_simplex(graph)

    assignments = {meter: [] for meter in meters}
    loads = Counter({gateway: 0 for gateway in gateways})

    for (meter, gateway), record in options.items():
        selected = flow.get(
            ("gateway", gateway), {}
        ).get(("meter", meter), 0)

        if not selected:
            continue

        metric, src, dst, _ = record

        assignments[meter].append({
            "gateway_site_id": gateway,
            "metric": metric,
            "src": src,
            "dst": dst,
        })

        loads[gateway] += 1

    for records in assignments.values():
        records.sort(
            key=lambda r: (
                r["metric"],
                r["gateway_site_id"],
                r["src"],
                r["dst"],
            )
        )

        for index, record in enumerate(records):
            record["role"] = (
                "primary" if index == 0 else "secondary"
            )

    histogram = {
        count: 0 for count in range(redundancy + 1)
    }

    for records in assignments.values():
        histogram[len(records)] += 1

    return {
        "gateway_capacity": gateway_capacity,
        "required_gateways": redundancy,
        "assignments": assignments,
        "gateway_loads": dict(loads),
        "association_histogram": histogram,
        "total_meters": len(meters),
        "served_meters": len(meters) - histogram[0],
        "fully_redundant_meters": histogram[redundancy],
        "total_associations": sum(loads.values()),
        "total_metric": sum(
            record["metric"]
            for records in assignments.values()
            for record in records
        ),
        "success": histogram[redundancy] == len(meters),
    }
