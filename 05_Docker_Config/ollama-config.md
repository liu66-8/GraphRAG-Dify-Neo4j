# Ollama Local Model Configuration

## 1. Runtime Environment

- Platform: Windows
- Service: Ollama
- API Endpoint (Windows): http://localhost:11434
- API Port: 11434

## 2. Installed Models

### LLM
- Model: qwen3.5:2b
- Parameters: 2.3B
- Size: Approximately 2.7 GB
- Quantization: Q8_0
- Capabilities: completion, vision, tools, thinking

### Embedding
- Model: bge-m3:latest
- Family: BERT
- Size: Approximately 1.2 GB
- Embedding Dimensions: 1024
- Quantization: F16
- Context Length: 8192

## 3. API Verification

Verified using:

ollama list

Invoke-RestMethod http://localhost:11434/api/tags

Both models were successfully detected.

## 4. Dify Integration

Ollama runs on the Windows host.

Important:
- localhost inside a Docker container is not the Windows host.
- Docker-to-Windows connectivity must be configured separately.
- Verify the appropriate host address and Dify model provider settings before deployment.

## 5. Security

- Do not upload API credentials.
- Do not upload private configuration files.
