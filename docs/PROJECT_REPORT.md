# SMART COURIER PLANNING SYSTEM

**Course:** Design and Analysis of Algorithms (DAA)  
**Project type:** Integrated Python application with React frontend  
**Student:** ____________________  
**Roll Number:** ____________________  
**Section / Semester:** ____________________  
**Submitted to:** ____________________

---

## Abstract

The Smart Courier Planning System is designed to demonstrate how important algorithmic techniques can be combined to solve a practical delivery-planning problem. A courier company receives parcels with different weights, delivery deadlines, priorities and destinations. The company must decide which parcels should be loaded into each vehicle, in what order parcels should be prioritized, and which route should be followed to complete deliveries efficiently.

The application combines sorting, 0/1 Knapsack using Dynamic Programming, Dijkstra's shortest-path algorithm and a nearest-neighbor approximation for the Travelling Salesperson Problem (TSP). A Python backend performs the calculations and exposes the result through a small HTTP API. A React frontend allows the user to change the number of vehicles, vehicle capacity and parcel details, then view the updated graph, assignments, routes and execution-time measurements.

## Phase 1 — Courier Problem Design and Planning

### Problem definition

A dispatch centre has a set of parcels and a fleet of delivery vehicles. Every parcel has an identifier, name, weight, deadline, priority and destination. Each vehicle has a maximum payload capacity. The system must prioritize urgent parcels, select a feasible combination of parcels for each trip and calculate a short visiting sequence for the selected destinations.

### Input and output

**Inputs:** parcel list, number of vehicles, payload capacity per vehicle, parcel weight, deadline, priority and destination.  
**Outputs:** sorted dispatch queue, selected parcels per vehicle, unassigned parcels, weighted customer graph, shortest-path distances, delivery route sequence, route distance and runtime measurements.

### Data structures

Parcels are stored as records (Python dictionaries / JSON objects). The customer network is represented as an adjacency dictionary containing weighted edges. A two-dimensional DP table is used by the knapsack algorithm. A min-priority queue is used by Dijkstra's algorithm. The React graph uses returned node coordinates and edges to draw the network.

### Overall workflow

1. Validate parcel details and sort the queue by earliest deadline, then highest priority.
2. Run 0/1 Knapsack for each vehicle using the remaining parcel list and that vehicle's capacity.
3. Build a weighted graph containing the depot and all unique customer destinations.
4. Run Dijkstra to obtain shortest-path distances between graph nodes.
5. Use nearest-neighbor TSP approximation to create one depot-returning route per vehicle.
6. Measure the runtime of each algorithm and display the results on the dashboard.

## Phase 2 — Package Prioritization and Box Filling

The application uses Python's built-in Timsort to arrange parcels by deadline in ascending order. If two parcels have the same deadline, the parcel with the higher priority is placed first. This produces a practical dispatch queue and has O(n log n) time complexity.

The 0/1 Knapsack problem is used to select parcels for a vehicle. Each parcel can either be selected once or not selected. Parcel weight is the knapsack weight. The value score rewards a higher priority and an earlier deadline. The DP recurrence is:

`DP[i][c] = max(DP[i-1][c], DP[i-1][c-weight[i]] + value[i])`

The second option is considered only when the parcel fits in the current capacity. The selected set is reconstructed by tracing backwards through the DP table. The backend repeats this process for each vehicle using the parcels that remain. The output includes the selected parcel list, total vehicle load and the DP score. Time complexity for one vehicle is O(nW), where n is the number of available parcels and W is the integer capacity.

## Phase 3 — Route Maker and Graph Processing

The graph contains a central node named Depot and one node for every unique delivery destination. In this academic model, nodes are placed on a synthetic two-dimensional coordinate plane. Every pair of nodes is connected, and the edge weight is calculated using Euclidean distance:

`d(A,B) = sqrt((xB-xA)^2 + (yB-yA)^2)`

Dijkstra's algorithm is executed from every graph node using a min-heap priority queue. It calculates shortest-path distances and provides the distance matrix used by route planning. The route planner then applies the nearest-neighbor heuristic: start at the depot, repeatedly visit the closest unvisited destination assigned to the vehicle, and finally return to the depot. The final route and its total distance are displayed for each vehicle.

Nearest-neighbor is an approximation for TSP. It is easy to understand and efficient for a classroom demonstration, but it does not guarantee the globally shortest possible tour. The graph uses straight-line distances rather than live road distances, traffic or turn restrictions.

## Phase 4 — Performance Testing and Optimization

The dashboard measures sorting, knapsack, Dijkstra and route-planning time with Python's high-resolution `time.perf_counter()` timer. The values are returned in milliseconds and shown in a runtime comparison chart. Because the test runs locally, the exact values may vary with hardware, operating-system load, number of parcels, number of destinations and fleet configuration.

### Test cases

| Test | Configuration | Expected behaviour |
|---|---|---|
| TC-01 | Default parcels, 2 vehicles, 12 kg | Assign parcels within each vehicle's capacity and generate routes |
| TC-02 | Increase vehicles to 4 | Fleet assignments and route count are recalculated |
| TC-03 | Reduce capacity to 5 kg | Each vehicle's selected load stays at or below 5 kg; some parcels may remain unassigned |
| TC-04 | Add a new parcel | Parcel appears in the sorted queue and its destination is added to the graph |
| TC-05 | Remove a parcel | Parcel is removed from the next plan and unused destination nodes disappear |
| TC-06 | Same deadline, different priorities | Higher-priority parcel appears first among tied deadlines |

### Optimization opportunities

For a larger real-world system, a sparse road-network graph can replace the complete synthetic graph. A KD-tree or R-tree can speed up nearby-stop lookup. A* can be used when a suitable heuristic is available. A 2-opt local-search improvement can refine nearest-neighbor routes. Shortest-path results can be cached when the graph has not changed. More advanced fleet allocation could use a multi-vehicle optimization model rather than sequential knapsack runs.

## Phase 5 — Final Report and Demonstration

The project includes a React dashboard with four main views: Overview, Parcel Manager, Routes & Fleet and Performance Lab. The user can change vehicle count and capacity, edit parcel fields, add or delete parcels and rerun the planner. The overview displays key delivery metrics, a live graph, vehicle utilization and the priority queue. The route view displays each vehicle's route. The performance view displays algorithm runtimes and complexity notes. The Export button downloads the current inputs and calculated result as a JSON file.

### Demonstration sequence

1. Start the Python API and React development server using the README instructions.
2. Open the local Vite URL in a browser and confirm the API status indicator.
3. Run the planner with the default data and show the graph, parcel queue and vehicle assignments.
4. Increase the vehicle count and recalculate. Explain that the fleet assignments and routes are recalculated.
5. Reduce vehicle capacity and show how the DP selection changes and whether any parcels remain unassigned.
6. Add a parcel with a different destination, run again and show the graph update.
7. Open Routes & Fleet to explain the route order and distance.
8. Open Performance Lab to explain the runtime chart and algorithm complexities.
9. Export the JSON results as supporting evidence.

### Conclusion

The project demonstrates the integration of multiple DAA concepts in a single working application. Sorting supports parcel prioritization, dynamic programming supports capacity-constrained package selection, Dijkstra supports shortest-path calculations, and a TSP heuristic creates a practical route for each vehicle. The React interface makes the algorithm outputs interactive and easier to demonstrate. The system can be extended in future with real road maps, traffic information, vehicle-specific capacities and improved route optimization.
