"""Courier Planner API - standard-library only."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json, math, time, os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PARCELS = [
 {"id":"P101","name":"Medical kit","weight":3,"deadline":"10:30","priority":5,"destination":"North Market"},
 {"id":"P102","name":"Books bundle","weight":5,"deadline":"13:00","priority":2,"destination":"City Library"},
 {"id":"P103","name":"Electronics","weight":4,"deadline":"11:15","priority":4,"destination":"Tech Park"},
 {"id":"P104","name":"Documents","weight":1,"deadline":"09:45","priority":5,"destination":"Court Road"},
 {"id":"P105","name":"Clothing box","weight":6,"deadline":"16:00","priority":1,"destination":"Lake View"},
 {"id":"P106","name":"Grocery parcel","weight":2,"deadline":"12:00","priority":3,"destination":"Green Avenue"},
 {"id":"P107","name":"Laptop","weight":3,"deadline":"10:50","priority":5,"destination":"Tech Park"},
 {"id":"P108","name":"Kitchen items","weight":4,"deadline":"15:30","priority":2,"destination":"Old Town"},
]
COORDS = {"Depot":(50,50),"North Market":(22,76),"City Library":(40,83),"Tech Park":(78,72),"Court Road":(25,40),"Lake View":(82,30),"Green Avenue":(58,22),"Old Town":(15,18),"West End":(8,55),"Airport":(92,88),"University":(65,92),"Station":(45,12)}

def distance(a,b):
    return round(math.hypot(a[0]-b[0],a[1]-b[1]), 2)

def dijkstra(graph, start):
    import heapq
    dist={n:float('inf') for n in graph}; prev={n:None for n in graph}; dist[start]=0
    pq=[(0,start)]
    while pq:
        d,u=heapq.heappop(pq)
        if d != dist[u]: continue
        for v,w in graph[u].items():
            nd=d+w
            if nd<dist[v]: dist[v]=nd; prev[v]=u; heapq.heappush(pq,(nd,v))
    return dist,prev

def knapsack(items, capacity):
    # 0/1 dynamic programming; value rewards priority and an earlier deadline.
    n=len(items); dp=[[0]*(capacity+1) for _ in range(n+1)]
    for i,item in enumerate(items,1):
        wt=max(1,int(item['weight'])); value=int(item['priority'])*20 + max(0, 240-(int(item['deadline'][:2])*60+int(item['deadline'][3:]))//4)
        for c in range(capacity+1):
            dp[i][c]=dp[i-1][c]
            if wt<=c: dp[i][c]=max(dp[i][c],dp[i-1][c-wt]+value)
    chosen=[]; c=capacity
    for i in range(n,0,-1):
        if dp[i][c] != dp[i-1][c]:
            chosen.append(items[i-1]); c-=max(1,int(items[i-1]['weight']))
    return list(reversed(chosen)), dp[-1][-1], dp

def benchmark_samples(fn, samples=24, repeats=12):
    """Return per-run millisecond samples from repeated local measurements."""
    results=[]
    for _ in range(samples):
        start=time.perf_counter_ns()
        for _ in range(repeats):
            fn()
        elapsed=(time.perf_counter_ns()-start)/1_000_000/repeats
        results.append(round(elapsed, 6))
    return results

def run_knapsack_batch(items, vehicles, capacity):
    remaining=list(items)
    for _ in range(vehicles):
        if not remaining: break
        chosen,_,_=knapsack(remaining,capacity)
        chosen_ids={p['id'] for p in chosen}
        if not chosen_ids: break
        remaining=[p for p in remaining if p['id'] not in chosen_ids]

def run_tsp_batch(fleet, all_dist):
    for vehicle in fleet:
        stops=list(dict.fromkeys(p['destination'] for p in vehicle['parcels']))
        current='Depot'
        while stops:
            nxt=min(stops,key=lambda node:all_dist[current][node])
            current=nxt
            stops.remove(nxt)

def vehicle_knapsack_samples(sorted_parcels, vehicle_index, capacity, samples=24):
    remaining=list(sorted_parcels)
    for _ in range(vehicle_index):
        chosen,_,_=knapsack(remaining,capacity)
        chosen_ids={p['id'] for p in chosen}
        if not chosen_ids: break
        remaining=[p for p in remaining if p['id'] not in chosen_ids]
    if not remaining: return [0.0]*samples
    return benchmark_samples(lambda: knapsack(remaining,capacity), samples=samples, repeats=6)

def vehicle_tsp_samples(vehicle, all_dist, samples=24):
    stops=list(dict.fromkeys(p['destination'] for p in vehicle['parcels']))
    def route_work():
        remaining=list(stops); current='Depot'
        while remaining:
            nxt=min(remaining,key=lambda node:all_dist[current][node])
            current=nxt; remaining.remove(nxt)
    return benchmark_samples(route_work, samples=samples, repeats=6)

def solve(payload):
    parcels=payload.get('parcels', DEFAULT_PARCELS)
    vehicles=max(1,min(8,int(payload.get('vehicles',2))))
    capacity=max(1,min(100,int(payload.get('capacity',12))))
    # Normalize / validate parcel records.
    clean=[]
    for i,p in enumerate(parcels):
        try:
            hh,mm=map(int,p.get('deadline','17:00').split(':'))
            if not (0<=hh<24 and 0<=mm<60): raise ValueError()
            wt=max(1,int(p.get('weight',1))); pri=max(1,min(5,int(p.get('priority',3))))
            dest=p.get('destination') or f"Customer {i+1}"
            if dest not in COORDS:
                # deterministic placement for user-added destinations
                seed=sum(ord(ch) for ch in dest); COORDS[dest]=(12+(seed*7)%78,12+(seed*13)%78)
            clean.append({"id":str(p.get('id') or f'P{i+1}'),"name":str(p.get('name') or 'Parcel'),"weight":wt,"deadline":f'{hh:02d}:{mm:02d}',"priority":pri,"destination":dest})
        except Exception: continue
    t=time.perf_counter(); sorted_parcels=sorted(clean,key=lambda p:(p['deadline'], -p['priority'])); sort_ms=(time.perf_counter()-t)*1000
    t=time.perf_counter(); remaining=sorted_parcels[:]; fleet=[]; total_value=0
    for vi in range(vehicles):
        if not remaining: break
        chosen,value,dp=knapsack(remaining,capacity)
        # If no parcel fits, keep an empty vehicle rather than looping.
        ids={p['id'] for p in chosen}; remaining=[p for p in remaining if p['id'] not in ids]
        fleet.append({"vehicle":f"Vehicle {vi+1}","parcels":chosen,"load":sum(p['weight'] for p in chosen),"capacity":capacity,"dp_value":value})
        total_value+=value
    knapsack_ms=(time.perf_counter()-t)*1000
    # Complete weighted graph over depot and all unique customer destinations.
    nodes=['Depot']+list(dict.fromkeys(p['destination'] for p in clean))
    graph={u:{} for u in nodes}
    for i,u in enumerate(nodes):
        for v in nodes[i+1:]:
            w=distance(COORDS[u],COORDS[v]); graph[u][v]=w; graph[v][u]=w
    t=time.perf_counter(); all_dist={n:dijkstra(graph,n)[0] for n in nodes}; dijkstra_ms=(time.perf_counter()-t)*1000
    t=time.perf_counter(); routes=[]
    for v in fleet:
        stops=list(dict.fromkeys(p['destination'] for p in v['parcels']))
        current='Depot'; route=['Depot']; length=0
        while stops:
            nxt=min(stops,key=lambda n:all_dist[current][n]); length+=all_dist[current][nxt]; route.append(nxt); current=nxt; stops.remove(nxt)
        if len(route)>1: length+=all_dist[current]['Depot']; route.append('Depot')
        routes.append({"vehicle":v['vehicle'],"route":route,"distance":round(length,2),"parcels":v['parcels']})
    tsp_ms=(time.perf_counter()-t)*1000
    total_distance=round(sum(r['distance'] for r in routes),2)
    # Histogram samples: repeated measurements for the current live configuration.
    sort_samples=benchmark_samples(lambda: sorted(clean,key=lambda p:(p['deadline'],-p['priority'])))
    knapsack_samples=benchmark_samples(lambda: run_knapsack_batch(sorted_parcels,vehicles,capacity), repeats=6)
    dijkstra_samples=benchmark_samples(lambda: [dijkstra(graph,n)[0] for n in nodes], repeats=3)
    tsp_samples=benchmark_samples(lambda: run_tsp_batch(fleet,all_dist), repeats=6)
    vehicle_runtime=[]
    for vi, vehicle in enumerate(fleet):
        vehicle_runtime.append({"vehicle":vehicle["vehicle"],"load":vehicle["load"],"capacity":capacity,"parcels":len(vehicle["parcels"]),"knapsack_samples":vehicle_knapsack_samples(sorted_parcels,vi,capacity),"tsp_samples":vehicle_tsp_samples(vehicle,all_dist)})
    # Use sample means for the headline timings so cards and histograms agree.
    sort_ms=sum(sort_samples)/len(sort_samples) if sort_samples else sort_ms
    knapsack_ms=sum(knapsack_samples)/len(knapsack_samples) if knapsack_samples else knapsack_ms
    dijkstra_ms=sum(dijkstra_samples)/len(dijkstra_samples) if dijkstra_samples else dijkstra_ms
    tsp_ms=sum(tsp_samples)/len(tsp_samples) if tsp_samples else tsp_ms
    # Graph edges are emitted for rendering and update when parcels/vehicles change.
    edges=[{"from":u,"to":v,"weight":w} for u in nodes for v,w in graph[u].items() if nodes.index(u)<nodes.index(v)]
    node_data=[{"id":n,"x":COORDS[n][0],"y":COORDS[n][1],"kind":"depot" if n=='Depot' else "customer"} for n in nodes]
    return {"sorted_parcels":sorted_parcels,"fleet":fleet,"unassigned":remaining,"routes":routes,"graph":{"nodes":node_data,"edges":edges},"metrics":{"sort_ms":round(sort_ms,4),"knapsack_ms":round(knapsack_ms,4),"dijkstra_ms":round(dijkstra_ms,4),"tsp_ms":round(tsp_ms,4),"total_distance":total_distance,"parcels":len(clean),"vehicles_used":len(fleet),"capacity_per_vehicle":capacity},"runtime_samples":{"Sorting":sort_samples,"Knapsack":knapsack_samples,"Dijkstra":dijkstra_samples,"TSP":tsp_samples},"vehicle_runtime":vehicle_runtime,"algorithm_notes":{"sorting":"Python Timsort: deadline ascending, then priority descending (O(n log n)).","knapsack":"0/1 Dynamic Programming per vehicle (O(n × capacity)); maximizes priority/deadline score under weight capacity.","shortest_path":"Dijkstra with a min-heap on a weighted, undirected complete graph.","route_planning":"Nearest-neighbor TSP approximation per vehicle; route returns to Depot."}}

class Handler(BaseHTTPRequestHandler):
    def _send(self, code, data):
        body=json.dumps(data).encode(); self.send_response(code); self.send_header('Content-Type','application/json'); self.send_header('Access-Control-Allow-Origin','*'); self.send_header('Access-Control-Allow-Headers','Content-Type'); self.send_header('Access-Control-Allow-Methods','GET,POST,OPTIONS'); self.end_headers(); self.wfile.write(body)
    def do_OPTIONS(self): self._send(200,{"ok":True})
    def do_GET(self):
        if self.path=='/api/health': self._send(200,{"status":"ok","service":"Courier Planner API"})
        elif self.path=='/api/sample': self._send(200,{"parcels":DEFAULT_PARCELS,"destinations":list(COORDS.keys())[1:]})
        else: self._send(404,{"error":"Not found"})
    def do_POST(self):
        if self.path!='/api/plan': self._send(404,{"error":"Not found"}); return
        try:
            n=int(self.headers.get('Content-Length','0')); payload=json.loads(self.rfile.read(n) or b'{}'); self._send(200,solve(payload))
        except Exception as e: self._send(400,{"error":str(e)})
    def log_message(self,*args): pass

if __name__=='__main__':
    port=int(os.environ.get('PORT','8000')); print(f'Courier Planner API running at http://localhost:{port}'); ThreadingHTTPServer(('127.0.0.1',port),Handler).serve_forever()
