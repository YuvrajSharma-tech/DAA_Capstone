# API and Algorithm Notes

## Request format

`POST /api/plan` receives a JSON object with `parcels`, `vehicles`, and `capacity`. Parcel fields are `id`, `name`, `weight` (kg), `deadline` (`HH:MM`), `priority` (1–5), and `destination`.

## Processing pipeline

1. **Validation and sorting:** valid parcel records are normalized. Python's built-in Timsort orders deadline ascending and priority descending. Complexity: O(n log n).
2. **Package selection:** for each vehicle, a 0/1 knapsack DP table is built for remaining parcels. A parcel's score rewards higher priority and earlier deadline. Complexity per vehicle: O(nW), where W is the integer capacity.
3. **Graph generation:** one depot node plus each unique destination is used. Every pair of nodes is connected with Euclidean edge weight. Graph data is returned to the React graph view.
4. **Shortest paths:** Dijkstra is run from every node using a min-heap. For this adjacency-map implementation, the usual bound is O((V+E) log V) per source.
5. **Route planning:** each vehicle visits its assigned unique destinations by nearest-neighbor order, then returns to the depot. This is a heuristic TSP approximation.

## Response fields

- `sorted_parcels`: dispatch order.
- `fleet`: vehicle capacity, load, DP value and selected parcels.
- `unassigned`: parcels that did not fit in the configured fleet.
- `graph.nodes`, `graph.edges`: graph geometry and weighted edges for visualization.
- `routes`: ordered stops, route distance and parcels for each vehicle.
- `metrics`: measured milliseconds for sorting, knapsack, Dijkstra and TSP, plus total distance and counts.

## Limitations

This is an academic simulation. The map is synthetic and uses straight-line distance rather than road-network distance, traffic or turn restrictions. Knapsack selection is sequential across vehicles; changing vehicle order can change which parcels are selected. The nearest-neighbor heuristic does not guarantee an optimal TSP tour.
