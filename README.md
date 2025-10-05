# Multi-Agent Small Language Model System

A sophisticated multi-agent system built with Small Language Models (SLMs) for local deployment. This project demonstrates how to create intelligent customer service systems using specialized agents that can seamlessly handoff conversations based on user intent.

## 🚀 Features

- **Multi-Agent Architecture**: Specialized agents for different domains (Triage, FAQ, Seat Booking)
- **Seamless Handoffs**: Intelligent conversation routing between agents
- **Local Deployment**: Runs entirely on consumer hardware with VLLM
- **GGUF Quantization**: Efficient memory usage with quantized models
- **Rich CLI**: Interactive terminal interface for testing agents
- **OpenAI Agents SDK**: Built on the powerful OpenAI Agents framework

## 🏗️ Architecture

### Agents

1. **Triage Agent**: Routes incoming requests to appropriate specialists
2. **FAQ Agent**: Handles WiFi, baggage, and general airline questions
3. **Seat Booking Agent**: Manages seat changes and booking modifications

### Technology Stack

- **Language Model**: Salesforce Llama-xLAM-2-8b-fc-r (quantized)
- **Agent Framework**: OpenAI Agents SDK
- **Local Serving**: VLLM with tool calling support
- **CLI Interface**: Rich terminal output
- **Configuration**: YAML-based configuration

## 📋 Prerequisites

- Python 3.10+
- NVIDIA GPU (recommended: 16GB+ VRAM)
- VLLM server running locally

## 🛠️ Installation

### 1. Clone the Repository

```bash
git clone https://github.com/dk67604/multi-agent-slm.git
cd multi-agent-slm
```

### 2. Install Dependencies

```bash
uv sync
```

### 3. Start VLLM Server

For quantized GGUF model:
```bash
vllm serve /path/to/Llama-xLAM-2-8b-fc-r-Q4_K_M.gguf \
  --tokenizer Salesforce/Llama-xLAM-2-8b-fc-r \
  --tool-parser-plugin ./xlam_tool_call_parser.py \
  --tool-call-parser xlam \
  --enable-auto-tool-choice \
  --tensor-parallel-size 1 \
  --max-model-len 32000
```

For standard model:
```bash
vllm serve Salesforce/Llama-xLAM-2-8b-fc-r \
  --enable-auto-tool-choice \
  --tool-parser-plugin ./xlam_tool_call_parser.py \
  --tool-call-parser xlam \
  --tensor-parallel-size 1 \
  --max-model-len 32000
```

### 4. Configure the System

Update `config.yaml` with your model path:

```yaml
openai:
  base_url: "http://localhost:8000/v1"
  api_key: "sk-placeholder"
  model: "/path/to/your/model.gguf"  # or "Salesforce/Llama-xLAM-2-8b-fc-r"
```

## 🎯 Usage

### Interactive Mode

Start the airline customer service system:

```bash
python -m multi_agent_slm.cli run airline --interactive
```

### Available Commands

```bash
# List available examples
python -m multi_agent_slm.cli examples

# Run airline agents interactively
python -m multi_agent_slm.cli run airline --interactive

# Show configuration
python -m multi_agent_slm.cli config --show
```

## 💬 Example Conversation

```
🚀 Multi-Agent Airline System started!
Ask about WiFi, baggage, seating, or seat changes!

Enter your message: I need help changing my seat
Triage Agent: [Routes to Seat Booking Agent]
Seat Booking Agent: I'd be happy to help you change your seat! What's your confirmation number?

Enter your message: My confirmation number is ABC123
Seat Booking Agent: Great! What seat would you like to change to?

Enter your message: 14D
Seat Booking Agent: I've updated your seat to 14D for confirmation number ABC123.

Enter your message: How do I connect to WiFi?
Seat Booking Agent: [Transfers back to Triage]
Triage Agent: [Routes to FAQ Agent]
FAQ Agent: We have free wifi on the plane, join Airline-Wifi.
```

## 🔧 Development

### Setup Development Environment

```bash
uv sync --extra dev
pre-commit install
```

### Project Structure

```
multi-agent-slm/
├── multi_agent_slm/
│   ├── agents/
│   │   └── airline_agents.py      # Airline customer service agents
│   ├── cli.py                     # Rich CLI interface
│   ├── client.py                  # OpenAI client configuration
│   └── config.py                  # Configuration management
├── config.yaml                    # System configuration
├── medium_article_multi_agent_slm.md  # Technical article
├── multi_agent_workflow_prompt_template.md  # Prompt engineering guide
└── tests/                         # Test suite
```

### Key Components

- **Agent System**: Specialized agents with handoff capabilities
- **Client Configuration**: Custom OpenAI client for VLLM integration
- **SDK Modifications**: Enhanced multi-provider support for local models
- **Prompt Engineering**: Optimized prompts for SLM performance

## 📚 Documentation

- **[Medium Article](medium_article_multi_agent_slm.md)**: Comprehensive technical guide
- **[Prompt Template](multi_agent_workflow_prompt_template.md)**: Multi-agent prompt engineering
- **[GitHub Repository](https://github.com/dk67604/multi-agent-slm)**: Source code and issues

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Salesforce** for the xLAM-2 model
- **OpenAI** for the Agents SDK
- **VLLM** team for local model serving
- **Rich** library for beautiful terminal interfaces

## 🔗 Links

- **Repository**: [https://github.com/dk67604/multi-agent-slm](https://github.com/dk67604/multi-agent-slm)
- **Medium Article**: [Technical Implementation Guide](medium_article_multi_agent_slm.md)
- **Prompt Engineering**: [Multi-Agent Workflow Template](multi_agent_workflow_prompt_template.md)

---

*Built with ❤️ for the AI community*