# Neo4j Docker Configuration

Container: graphrag-neo4j
Image: neo4j:5.26-community
Version: 5.26.35

Ports:
  HTTP: 7474
  Bolt: 7687

Database: neo4j

Volumes:
  Data: graphrag_neo4j_data
  Container Path: /data

Restart Policy: no

Authentication:
  Username: neo4j
  Password: <YOUR_NEO4J_PASSWORD>  # configure locally; never commit real credentials
