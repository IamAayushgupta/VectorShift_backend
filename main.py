# main.py

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any

app = FastAPI()

# Enable CORS for frontend requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class PipelineData(BaseModel):
    nodes: List[Dict[str, Any]]
    edges: List[Dict[str, Any]]

@app.get('/')
def read_root():
    return {'Ping': 'Pong'}

@app.post('/pipelines/parse')
def parse_pipeline(data: PipelineData):
    nodes = data.nodes
    edges = data.edges
    
    num_nodes = len(nodes)
    num_edges = len(edges)
    
    # 1. Gather all node IDs
    node_ids = {node['id'] for node in nodes}
    
    # 2. Build adjacency list
    adj = {node_id: [] for node_id in node_ids}
    for edge in edges:
        source = edge.get('source')
        target = edge.get('target')
        # Only add valid connections between existing nodes
        if source in adj and target in node_ids:
            adj[source].append(target)
            
    # 3. Cycle detection using coloring DFS
    # visited map values: 0 = unvisited, 1 = visiting, 2 = visited
    visited = {}
    
    def has_cycle(node):
        visited[node] = 1 # Mark as visiting (in recursion stack)
        for neighbor in adj.get(node, []):
            state = visited.get(neighbor, 0)
            if state == 1:
                return True # Found cycle back-edge
            elif state == 0:
                if has_cycle(neighbor):
                    return True
        visited[node] = 2 # Mark as visited (fully processed)
        return False

    is_dag = True
    for node in node_ids:
        if visited.get(node, 0) == 0:
            if has_cycle(node):
                is_dag = False
                break
                
    return {
        'num_nodes': num_nodes,
        'num_edges': num_edges,
        'is_dag': is_dag
    }
