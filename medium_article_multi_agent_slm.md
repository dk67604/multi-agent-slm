# Building Multi-Agent Systems with Small Language Models: A Practical Guide

## Introduction

The landscape of artificial intelligence is rapidly evolving, with large language models (LLMs) dominating headlines and enterprise deployments. However, there's an emerging trend that's quietly revolutionizing how we think about AI systems: **multi-agent architectures powered by small language models (SLMs)**.

While large models like GPT-4 and Claude excel at complex reasoning tasks, they come with significant computational overhead, latency, and cost implications. Small language models, on the other hand, offer a compelling alternative for specific use cases, especially when deployed in carefully orchestrated multi-agent systems.

In this article, we'll explore how to build a practical multi-agent customer service system using the **Salesforce/Llama-xLAM-2-8b-fc-r** model, served locally with VLLM on consumer hardware. We'll demonstrate how to overcome the limitations of small models by leveraging specialized agents, each with focused responsibilities and seamless handoff mechanisms.

## Why Multi-Agent Systems with SLMs?

### The Efficiency Advantage

Traditional monolithic AI systems often struggle with:
- **High computational costs** for simple tasks
- **Latency issues** due to model size
- **Limited specialization** across diverse use cases
- **Resource constraints** on edge devices

Multi-agent systems with SLMs address these challenges by:

1. **Specialized Expertise**: Each agent focuses on a specific domain, becoming highly effective within its scope
2. **Resource Efficiency**: Smaller models require less memory and compute power
3. **Parallel Processing**: Multiple agents can handle different requests simultaneously
4. **Local Deployment**: SLMs can run efficiently on consumer hardware

### The xLAM-2 Advantage

Salesforce's Llama-xLAM-2-8b-fc-r represents a new generation of language models optimized for:
- **Function calling capabilities** with tool use support
- **Efficient inference** on consumer GPUs
- **Strong performance** in specialized tasks
- **Local deployment** without cloud dependencies
- **GGUF quantization support** for memory-efficient deployment (Q4_K_M recommended)

## Technical Setup: VLLM with Tool Calling Support

### Hardware Requirements

Our setup runs on modest consumer hardware:
- **GPU**: NVIDIA RTX 5080 (16GB VRAM)
- **RAM**: 16GB system memory
- **Local deployment**: No cloud dependencies

### VLLM Configuration

To serve the xLAM-2 model with full tool-calling capabilities, we use VLLM with specific configuration:

```bash
# For standard model name
vllm serve Salesforce/Llama-xLAM-2-8b-fc-r \
  --enable-auto-tool-choice \
  --tool-parser-plugin ./xlam_tool_call_parser.py \
  --tool-call-parser xlam \
  --tensor-parallel-size 1 \
  --max-model-len 32000

# For quantized GGUF model (recommended for 8B models)
vllm serve /path/to/Llama-xLAM-2-8b-fc-r-Q4_K_M.gguf \
  --tokenizer Salesforce/Llama-xLAM-2-8b-fc-r \
  --tool-parser-plugin ./xlam_tool_call_parser.py \
  --tool-call-parser xlam \
  --enable-auto-tool-choice \
  --tensor-parallel-size 1 \
  --max-model-len 32000
```

**Key Configuration Parameters:**

- `--enable-auto-tool-choice`: Enables automatic tool selection based on context
- `--tool-parser-plugin`: Uses the xLAM-specific tool call parser
- `--tool-call-parser xlam`: Specifies the xLAM tool call format
- `--tensor-parallel-size 1`: Optimizes for single GPU deployment
- `--max-model-len 32000`: Sets context window for complex conversations

This configuration enables the model to handle tool calls efficiently, which is crucial for our multi-agent handoff system.

## Multi-Agent Architecture with OpenAI Agents SDK

### The Challenge: Connecting SLMs to Agent Frameworks

Most modern agent frameworks are designed around large language models with robust tool-calling capabilities. Adapting them for SLMs requires careful configuration and sometimes custom modifications.

We chose the **OpenAI Agents SDK** for its:
- **Flexible architecture** supporting multiple model providers
- **Built-in handoff mechanisms** for agent coordination
- **Tool integration** capabilities
- **Extensible design** for custom providers

### Custom Integration: Modifying the Agent SDK

The OpenAI Agents SDK includes a MultiProvider system for handling different model providers. However, our local VLLM setup with xLAM-2 required specific modifications to ensure proper model routing and tool calling support.

**Key Modifications to `multi_provider.py`:**

1. **Model Name Preservation**: Modified `_get_prefix_and_model_name()` to preserve the full `Salesforce/Llama-xLAM-2-8b-fc-r` model name without stripping the "Salesforce/" prefix:

```python
def _get_prefix_and_model_name(self, model_name: str | None) -> tuple[str | None, str | None]:
    if model_name is None:
        return None, None
    elif "/" in model_name and not model_name.startswith("Salesforce/"):
        prefix, model_name = model_name.split("/", 1)
        return prefix, model_name
    else:
        return None, model_name  # Preserves Salesforce/ prefix
```

2. **Salesforce Provider Routing**: Added specific handling for the "Salesforce" prefix to route to the OpenAI provider for custom models:

```python
def _get_prefix_and_model_name(self, model_name: str | None) -> tuple[str | None, str | None]:
    if model_name is None:
        return None, None
    elif "/" in model_name and not model_name.startswith("Salesforce/") and not model_name.startswith("/"):
        # Only split if it's not a Salesforce model and not a file path
        prefix, model_name = model_name.split("/", 1)
        return prefix, model_name
    else:
        return None, model_name

def _create_fallback_provider(self, prefix: str) -> ModelProvider:
    if prefix == "litellm":
        from ..extensions.models.litellm_provider import LitellmProvider
        return LitellmProvider()
    elif prefix == "Salesforce":
        # Use OpenAI provider for custom models
        return self.openai_provider
    elif prefix == "":
        # Empty prefix means local file path, use OpenAI provider
        return self.openai_provider
    else:
        raise UserError(f"Unknown prefix: {prefix}")
```

**Client Configuration Changes:**

3. **Custom Client Setup**: Created a custom client configuration to properly connect to the local VLLM server:

```python
def setup_openai_client(config_path: str = "config.yaml") -> AsyncOpenAI:
    # Disable tracing since we're using custom endpoint
    set_tracing_disabled(True)
    
    # Set OpenAI API to use chat completions instead of responses
    set_default_openai_api("chat_completions")
    
    # Create custom client pointing to VLLM server
    custom_client = AsyncOpenAI(
        base_url=config.openai.base_url,  # http://localhost:8000/v1
        api_key=config.openai.api_key     # sk-placeholder
    )
    
    # Set as default client for openai-agents
    set_default_openai_client(custom_client)
    
    return custom_client
```

**Configuration File (`config.yaml`):**

For model names:
```yaml
openai:
  base_url: "http://localhost:8000/v1"
  api_key: "sk-placeholder"
  model: "Salesforce/Llama-xLAM-2-8b-fc-r"
```

For quantized GGUF models (recommended for 8B models):
```yaml
openai:
  base_url: "http://localhost:8000/v1"
  api_key: "sk-placeholder"
  model: "/path/to/Llama-xLAM-2-8b-fc-r-Q4_K_M.gguf"
```

**VLLM Server Configuration for GGUF Models:**

When using quantized GGUF models, ensure your VLLM server is started with the correct flags:

```bash
vllm serve /path/to/Llama-xLAM-2-8b-fc-r-Q4_K_M.gguf \
  --tokenizer Salesforce/Llama-xLAM-2-8b-fc-r \
  --tool-parser-plugin ./xlam_tool_call_parser.py \
  --tool-call-parser xlam \
  --enable-auto-tool-choice \
  --tensor-parallel-size 1 \
  --max-model-len 32000
```

These modifications ensure that:
- The full model name is preserved throughout the request pipeline
- The Salesforce prefix is properly handled for custom models
- Local file paths are correctly identified and routed
- Tool calls are routed to the correct endpoint (chat completions vs responses)
- Quantized models work seamlessly with the multi-agent system
- The local VLLM server is properly integrated with the agent framework

The combination of these changes enables seamless integration between the agent framework and our local VLLM server, ensuring that tool calls and handoffs work correctly with the xLAM-2 model.

## Building the Multi-Agent Customer Service System

### Agent Specialization Strategy

Our customer service system implements three specialized agents:

1. **Triage Agent**: Routes incoming requests to appropriate specialists
2. **FAQ Agent**: Handles general questions about policies, services, and procedures
3. **Seat Booking Agent**: Manages seat changes and booking modifications

### Handoff Mechanisms

The system uses function-calling based handoffs, where agents can transfer conversations to other agents using predefined transfer functions:

- `transfer_to_faq_agent()`: Routes general questions to the FAQ specialist
- `transfer_to_seat_booking_agent()`: Routes seat-related requests to the booking specialist
- `transfer_to_triage_agent()`: Returns to the central routing agent

This approach ensures that each request reaches the most qualified agent while maintaining conversation context.

## Real-World Example: Multi-Agent Customer Service Flow

This scenario demonstrates how the system intelligently routes a customer through multiple specialized agents, starting with a seat change request and seamlessly transitioning to WiFi assistance and general flight information.

*[Screenshot Placeholder: Complete customer service conversation showing all three agents working together]*

The conversation flow shows the Triage Agent routing the initial seat change request to the Seat Booking Agent, the Seat Booking Agent handling the seat update, then transferring WiFi questions back to Triage, which routes to the FAQ Agent for WiFi assistance, and finally the FAQ Agent providing general flight information.

### Technical Implementation Details

The handoff mechanism works through function calls that are automatically generated by the OpenAI Agents SDK. When we configure handoffs between agents, the SDK creates transfer functions that agents can call:

```python
# Agent configuration with handoffs
triage_agent = Agent[AirlineAgentContext](
    name="Triage Agent",
    model=chat_model,
    instructions="Route requests to appropriate specialists...",
    handoffs=[
        faq_agent,
        handoff(agent=seat_booking_agent, on_handoff=on_seat_booking_handoff),
    ],
)

# This automatically creates:
# - transfer_to_faq_agent() function
# - transfer_to_seat_booking_agent() function

# FAQ Agent configuration
faq_agent.handoffs.append(triage_agent)
# This creates transfer_to_triage_agent() function
```

**How Agents Use Transfer Functions:**

The agents don't use conditional logic. Instead, they call the transfer functions directly based on their instructions:

```python
# Triage Agent instructions
instructions = """
When you receive a request, you MUST immediately call the appropriate transfer function.

Examples:
- WiFi question → call transfer_to_faq_agent()
- Seat change request → call transfer_to_seat_booking_agent()

You MUST use the transfer functions, don't just mention them.
"""

# The model learns to call these functions based on the instructions
# No explicit if statements needed
```

**Actual Handoff Flow:**

1. **User Input**: "I need to change my seat"
2. **Triage Agent**: Receives input, analyzes intent, calls `transfer_to_seat_booking_agent()`
3. **SDK**: Automatically handles the handoff, transfers context
4. **Seat Booking Agent**: Receives the conversation and responds

*[Code Screenshot Placeholder: Agent handoff implementation]*

---

*This article demonstrates the practical implementation of multi-agent systems with small language models. The code and configuration examples are based on real-world testing and deployment scenarios.*

**Keywords**: Multi-Agent Systems, Small Language Models, VLLM, Local AI Deployment, OpenAI Agents SDK, xLAM-2, Tool Calling
