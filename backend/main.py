from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any

app = FastAPI()

# Add CORS middleware to allow requests from the frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Allows the React frontend to make requests
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class Node(BaseModel):
    id: str
    type: str
    position: Dict[str, float]
    data: Dict[str, Any]

class Edge(BaseModel):
    source: str
    target: str
    sourceHandle: Any
    targetHandle: Any
    id: str

class Pipeline(BaseModel):
    nodes: List[Node]
    edges: List[Edge]

def is_dag(nodes, edges):
    adj = {node.id: [] for node in nodes}
    for edge in edges:
        adj[edge.source].append(edge.target)

    visited = set()
    recursion_stack = set()

    for node_id in adj:
        if node_id not in visited:
            if has_cycle(node_id, visited, recursion_stack, adj):
                return False
    return True

def has_cycle(node_id, visited, recursion_stack, adj):
    visited.add(node_id)
    recursion_stack.add(node_id)

    for neighbor in adj.get(node_id, []):
        if neighbor not in visited:
            if has_cycle(neighbor, visited, recursion_stack, adj):
                return True
        elif neighbor in recursion_stack:
            return True

    recursion_stack.remove(node_id)
    return False

@app.get('/')
def read_root():
    return {'Ping': 'Pong'}

@app.post('/pipelines/parse')
def parse_pipeline(pipeline: Pipeline):
    num_nodes = len(pipeline.nodes)
    num_edges = len(pipeline.edges)
    dag_check = is_dag(pipeline.nodes, pipeline.edges)
    
    return {
        "num_nodes": num_nodes,
        "num_edges": num_edges,
        "is_dag": dag_check
    }
