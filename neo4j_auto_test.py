import os
from py2neo import Graph
from dotenv import load_dotenv

load_dotenv()

uri = os.getenv('NEO4J_URI', 'bolt://localhost:7687')
username = os.getenv('NEO4J_USERNAME', 'neo4j')
password = os.getenv('NEO4J_PASSWORD', '98710567')

print(f"Testing connection to {uri} as {username} using py2neo")

try:
    graph = Graph(uri, auth=(username, password))
    # Try a simple query
    result = graph.run("RETURN 'Connection successful!' AS message").data()
    print(f"SUCCESS: {result[0]['message']}")
except Exception as e:
    print(f"FAILURE: {e}")
    exit(1)
