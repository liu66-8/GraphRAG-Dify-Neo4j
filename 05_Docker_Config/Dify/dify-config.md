# Dify Docker Deployment Configuration

## Basic Information

- Platform: Ubuntu 24.04 (WSL2)
- Deployment: Docker Compose
- Dify Version: 1.21.0
- Project Directory: /home/<your-user>/projects/dify-1.21.0/docker

## Configuration Files

- docker-compose.yaml
- docker-compose.middleware.yaml
- .env.example

## Running Services

- Dify API
- Dify Web
- Dify Worker
- PostgreSQL
- Redis
- Weaviate
- Nginx
- Plugin Daemon
- Sandbox

## Security

- Never upload .env
- Never upload passwords or API keys
- Configure credentials locally before deployment

## Notes

This project uses a local Neo4j database and Windows-hosted Ollama models.
