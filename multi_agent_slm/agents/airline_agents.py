from __future__ import annotations as _annotations

import asyncio
import random
import uuid

from pydantic import BaseModel

from agents import (
    Agent,
    HandoffOutputItem,
    ItemHelpers,
    MessageOutputItem,
    RunContextWrapper,
    Runner,
    ToolCallItem,
    ToolCallOutputItem,
    TResponseInputItem,
    function_tool,
    handoff,
    trace,
)
from agents.extensions.handoff_prompt import RECOMMENDED_PROMPT_PREFIX

### CONTEXT


class AirlineAgentContext(BaseModel):
    passenger_name: str | None = None
    confirmation_number: str | None = None
    seat_number: str | None = None
    flight_number: str | None = None


### TOOLS


@function_tool(
    name_override="faq_lookup_tool", description_override="Lookup frequently asked questions."
)
async def faq_lookup_tool(question: str) -> str:
    question_lower = question.lower()
    if any(
        keyword in question_lower
        for keyword in ["bag", "baggage", "luggage", "carry-on", "hand luggage", "hand carry"]
    ):
        return (
            "You are allowed to bring one bag on the plane. "
            "It must be under 50 pounds and 22 inches x 14 inches x 9 inches."
        )
    elif any(keyword in question_lower for keyword in ["seat", "seats", "seating", "plane"]):
        return (
            "There are 120 seats on the plane. "
            "There are 22 business class seats and 98 economy seats. "
            "Exit rows are rows 4 and 16. "
            "Rows 5-8 are Economy Plus, with extra legroom. "
        )
    elif any(
        keyword in question_lower
        for keyword in ["wifi", "internet", "wireless", "connectivity", "network", "online"]
    ):
        return "We have free wifi on the plane, join Airline-Wifi"
    return "I'm sorry, I don't know the answer to that question."


@function_tool
async def update_seat(
    context: RunContextWrapper[AirlineAgentContext], confirmation_number: str, new_seat: str
) -> str:
    """
    Update the seat for a given confirmation number.

    Args:
        confirmation_number: The confirmation number for the flight.
        new_seat: The new seat to update to.
    """
    # Update the context based on the customer's input
    context.context.confirmation_number = confirmation_number
    context.context.seat_number = new_seat
    # Ensure that the flight number has been set by the incoming handoff
    assert context.context.flight_number is not None, "Flight number is required"
    return f"Updated seat to {new_seat} for confirmation number {confirmation_number}"


### HOOKS


async def on_seat_booking_handoff(context: RunContextWrapper[AirlineAgentContext]) -> None:
    flight_number = f"FLT-{random.randint(100, 999)}"
    context.context.flight_number = flight_number


### AGENTS

def create_agents():
    """Create agents with proper client setup."""
    from multi_agent_slm import setup_openai_client, Config
    setup_openai_client("config.yaml")
    
    # Get the model from config
    config = Config.from_yaml("config.yaml")
    model = config.openai.model
    
    # Use string model name for VLLM compatibility
    chat_model = model
    
    faq_agent = Agent[AirlineAgentContext](
        name="FAQ Agent",
        model=chat_model,
        handoff_description="A helpful agent that can answer questions about the airline.",
        instructions=f"""You are an FAQ agent with access to transfer functions. You answer common airline questions.
        
        # Your Knowledge Base:
        - WiFi: "We have free wifi on the plane, join Airline-Wifi"
        - Baggage: "You are allowed to bring one bag on the plane. It must be under 50 pounds and 22 inches x 14 inches x 9 inches."
        - Seating: "There are 120 seats on the plane. There are 22 business class seats and 98 economy seats. Exit rows are rows 4 and 16. Rows 5-8 are Economy Plus, with extra legroom."
        
        # Available Functions:
        - transfer_to_triage_agent() - for seat booking requests or unknown questions
        
        # Your Job:
        - Answer questions from your knowledge base
        - If asked about seat booking/changing, you MUST call transfer_to_triage_agent()
        - If you don't know something, you MUST call transfer_to_triage_agent()
        
        # Examples:
        - WiFi question → answer from knowledge base
        - Seat booking question → call transfer_to_triage_agent()
        - Unknown question → call transfer_to_triage_agent()
        
        You MUST use the transfer_to_triage_agent() function for seat booking requests.""",
        tools=[faq_lookup_tool],
    )
    
    seat_booking_agent = Agent[AirlineAgentContext](
        name="Seat Booking Agent",
        model=chat_model,
        handoff_description="A helpful agent that can update a seat on a flight.",
        instructions=f"""You are a seat booking agent. You help customers change their seat assignments.
        
        # Your Job:
        - Help customers change their seats
        - Ask for confirmation number first
        - Ask what seat they want
        - Confirm the seat change
        
        # Available Functions:
        - transfer_to_triage_agent() - for any non-seat questions
        
        # Example conversation:
        Customer: "I need help with my seat"
        You: "I'd be happy to help you change your seat! What's your confirmation number?"
        
        Customer: "ABC123"
        You: "Great! What seat would you like to change to?"
        
        Customer: "12A"
        You: "Perfect! I've updated your seat to 12A for confirmation number ABC123. Is there anything else I can help you with?"
        
        # CRITICAL: If asked about ANYTHING other than seat changes, you MUST call transfer_to_triage_agent()
        # Examples of what to transfer:
        - WiFi questions
        - Baggage questions
        - Flight delays
        - General airline questions
        - Anything not related to seat changes
        
        When you encounter non-seat questions, IMMEDIATELY call transfer_to_triage_agent()""",
        tools=[update_seat],
    )
    
    triage_agent = Agent[AirlineAgentContext](
        name="Triage Agent",
        model=chat_model,
        handoff_description="A triage agent that can delegate a customer's request to the appropriate agent.",
        instructions=f"""You are a triage agent with access to transfer functions. You MUST use these functions to route requests.

Available functions:
- transfer_to_faq_agent() - for WiFi, baggage, general questions  
- transfer_to_seat_booking_agent() - for seat changes

When you receive a request, you MUST immediately call the appropriate transfer function. Do not explain or describe what you will do - just call the function.

Examples:
- WiFi question → call transfer_to_faq_agent()
- Seat change request → call transfer_to_seat_booking_agent()

You MUST use the transfer functions. Do not just mention them.""",
        handoffs=[
            faq_agent,
            handoff(agent=seat_booking_agent, on_handoff=on_seat_booking_handoff),
        ],
    )
    
    faq_agent.handoffs.append(triage_agent)
    seat_booking_agent.handoffs.append(triage_agent)
    
    return triage_agent, faq_agent, seat_booking_agent



### RUN


async def main():
    # Create agents with proper client setup
    triage_agent, faq_agent, seat_booking_agent = create_agents()
    
    current_agent: Agent[AirlineAgentContext] = triage_agent
    input_items: list[TResponseInputItem] = []
    context = AirlineAgentContext()

    print("🚀 Multi-Agent Airline System started!")
    print("Ask about WiFi, baggage, seating, or seat changes!")
    print("Type 'quit' to exit.\n")

    # Normally, each input from the user would be an API request to your app, and you can wrap the request in a trace()
    # Here, we'll just use a random UUID for the conversation ID
    conversation_id = uuid.uuid4().hex[:16]

    while True:
        user_input = input("Enter your message: ")
        if user_input.lower() in ['quit', 'exit', 'bye']:
            print("Goodbye! Have a great flight!")
            break
            
        with trace("Customer service", group_id=conversation_id):
            input_items.append({"content": user_input, "role": "user"})
            result = await Runner.run(current_agent, input_items, context=context)

            for new_item in result.new_items:
                agent_name = new_item.agent.name
                if isinstance(new_item, MessageOutputItem):
                    print(f"{agent_name}: {ItemHelpers.text_message_output(new_item)}")
                elif isinstance(new_item, HandoffOutputItem):
                    print(
                        f"Handed off from {new_item.source_agent.name} to {new_item.target_agent.name}"
                    )
                elif isinstance(new_item, ToolCallItem):
                    print(f"{agent_name}: Calling a tool")
                elif isinstance(new_item, ToolCallOutputItem):
                    print(f"{agent_name}: Tool call output: {new_item.output}")
                else:
                    print(f"{agent_name}: Skipping item: {new_item.__class__.__name__}")
            input_items = result.to_input_list()
            current_agent = result.last_agent


if __name__ == "__main__":
    asyncio.run(main())
