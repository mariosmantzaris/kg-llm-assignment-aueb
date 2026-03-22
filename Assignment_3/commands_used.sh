curl -fsSL https://ollama.com/install.sh | sh
ollama pull llama3
ollama pull phi3:medium
pip install ollama

# Other models you can try (phi3:mdeium performed best relative to its size):
# ollama pull qwen2.5:7b      # ~4.5GB - Best for structured output & JSON reliability
# ollama pull gemma2:9b        # ~5.5GB - Best overall balance
# ollama pull llama3.1:8b      # ~4.7GB - Improved version of llama3
# ollama pull phi3:mini        # ~2.3GB - Fastest, good for high-throughput
# ollama pull llama3.2:3b      # ~2GB - Latest small model, good speed