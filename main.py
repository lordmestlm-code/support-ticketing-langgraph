"""
Customer Support Ticketing System using LangGraph

This module implements a workflow for processing customer support tickets
with the following stages: triage → categorize → route → resolve
"""

from typing import TypedDict, Literal
from langgraph.graph import StateGraph, END


# Define the state schema for our workflow
class TicketState(TypedDict):
    """State that flows through the ticket processing pipeline."""
    ticket_id: str
    subject: str
    description: str
    priority: str
    category: str
    assigned_team: str
    resolution: str
    status: str


def triage_node(state: TicketState) -> TicketState:
    """Triage node: Analyze ticket and determine initial priority."""
    description = state["description"].lower()
    
    # Simple keyword-based priority detection
    if any(word in description for word in ["urgent", "asap", "critical", "down", "emergency"]):
        priority = "high"
    elif any(word in description for word in ["bug", "error", "issue", "problem"]):
        priority = "medium"
    else:
        priority = "low"
    
    print(f"[TRIAGE] Ticket {state['ticket_id']}: Priority set to {priority}")
    return {"priority": priority, "status": "triaged"}


def categorize_node(state: TicketState) -> TicketState:
    """Categorize node: Classify ticket into appropriate category."""
    description = state["description"].lower()
    
    # Simple keyword-based categorization
    if any(word in description for word in ["login", "password", "account", "access"]):
        category = "authentication"
    elif any(word in description for word in ["billing", "invoice", "payment", "charge"]):
        category = "billing"
    elif any(word in description for word in ["bug", "error", "crash", "broken"]):
        category = "technical"
    elif any(word in description for word in ["feature", "request", "suggest", "improve"]):
        category = "feature_request"
    else:
        category = "general"
    
    print(f"[CATEGORIZE] Ticket {state['ticket_id']}: Category set to {category}")
    return {"category": category, "status": "categorized"}


def route_node(state: TicketState) -> TicketState:
    """Route node: Assign ticket to appropriate team based on category."""
    category = state["category"]
    
    # Route to appropriate team
    team_mapping = {
        "authentication": "Identity Team",
        "billing": "Finance Team",
        "technical": "Engineering Team",
        "feature_request": "Product Team",
        "general": "Support Team",
    }
    
    assigned_team = team_mapping.get(category, "Support Team")
    print(f"[ROUTE] Ticket {state['ticket_id']}: Assigned to {assigned_team}")
    return {"assigned_team": assigned_team, "status": "routed"}


def resolve_node(state: TicketState) -> TicketState:
    """Resolve node: Generate resolution based on category and priority."""
    category = state["category"]
    priority = state["priority"]
    
    # Generate resolution based on category
    resolution_templates = {
        "authentication": "Password reset link sent. Please check your email.",
        "billing": "Billing team will review your invoice and contact you within 24 hours.",
        "technical": "Engineering team is investigating the issue. Ticket escalated for urgent attention.",
        "feature_request": "Thank you for your suggestion! Added to our product backlog.",
        "general": "Our support team will assist you. Average response time: 24 hours.",
    }
    
    resolution = resolution_templates.get(category, "Support team will contact you shortly.")
    
    # Add urgency note for high priority
    if priority == "high":
        resolution = f"[URGENT] {resolution}"
    
    print(f"[RESOLVE] Ticket {state['ticket_id']}: Resolution provided")
    return {"resolution": resolution, "status": "resolved"}


def should_escalate(state: TicketState) -> Literal["resolve", "escalate"]:
    """Conditional edge: Check if ticket needs escalation."""
    if state["priority"] == "high":
        return "escalate"
    return "resolve"


def escalate_node(state: TicketState) -> TicketState:
    """Escalate node: Handle high-priority tickets with immediate action."""
    print(f"[ESCALATE] Ticket {state['ticket_id']}: Escalated to senior support")
    return {
        "assigned_team": "Senior Support + Engineering",
        "resolution": "Ticket escalated. Senior support will contact you within 1 hour.",
        "status": "escalated"
    }


def create_ticket_graph() -> StateGraph:
    """Create and compile the ticket processing workflow."""
    
    # Create the graph
    workflow = StateGraph(TicketState)
    
    # Add nodes
    workflow.add_node("triage", triage_node)
    workflow.add_node("categorize", categorize_node)
    workflow.add_node("route", route_node)
    workflow.add_node("resolve", resolve_node)
    workflow.add_node("escalate", escalate_node)
    
    # Set entry point
    workflow.set_entry_point("triage")
    
    # Add edges
    workflow.add_edge("triage", "categorize")
    workflow.add_edge("categorize", "route")
    
    # Conditional routing: high priority goes to escalate, otherwise resolve
    workflow.add_conditional_edges(
        "route",
        should_escalate,
        {
            "escalate": "escalate",
            "resolve": "resolve"
        }
    )
    
    # End after resolve
    workflow.add_edge("resolve", END)
    workflow.add_edge("escalate", END)
    
    return workflow.compile()


def process_ticket(
    ticket_id: str,
    subject: str,
    description: str
) -> TicketState:
    """Process a single support ticket through the workflow."""
    
    # Initialize ticket state
    initial_state: TicketState = {
        "ticket_id": ticket_id,
        "subject": subject,
        "description": description,
        "priority": "",
        "category": "",
        "assigned_team": "",
        "resolution": "",
        "status": "pending"
    }
    
    # Create and run the workflow
    graph = create_ticket_graph()
    result = graph.invoke(initial_state)
    
    return result


def main():
    """Demonstrate the ticket processing workflow with sample tickets."""
    
    print("=" * 60)
    print("Customer Support Ticketing System - LangGraph Workflow")
    print("=" * 60)
    print()
    
    # Sample tickets to process
    tickets = [
        {
            "ticket_id": "TKT-001",
            "subject": "Can't login to my account",
            "description": "I forgot my password and need help logging in. This is urgent as I need to access my account ASAP."
        },
        {
            "ticket_id": "TKT-002",
            "subject": "Billing question",
            "description": "I was charged twice for my monthly subscription. Can you please look into this?"
        },
        {
            "ticket_id": "TKT-003",
            "subject": "App crashes on startup",
            "description": "There is a critical bug in the mobile app. It crashes every time I try to open it."
        },
        {
            "ticket_id": "TKT-004",
            "subject": "Feature suggestion",
            "description": "It would be great if you could add dark mode to the application. This would improve user experience."
        },
        {
            "ticket_id": "TKT-005",
            "subject": "General inquiry",
            "description": "Hi, I'd like to know more about your enterprise pricing plans. Please send me information."
        }
    ]
    
    # Process each ticket
    for ticket in tickets:
        print(f"\nProcessing {ticket['ticket_id']}: {ticket['subject']}")
        print("-" * 50)
        
        result = process_ticket(
            ticket_id=ticket["ticket_id"],
            subject=ticket["subject"],
            description=ticket["description"]
        )
        
        print(f"\n  Priority: {result['priority']}")
        print(f"  Category: {result['category']}")
        print(f"  Team: {result['assigned_team']}")
        print(f"  Resolution: {result['resolution']}")
        print(f"  Final Status: {result['status']}")
        print()
    
    print("=" * 60)
    print("All tickets processed successfully!")
    print("=" * 60)


if __name__ == "__main__":
    main()
