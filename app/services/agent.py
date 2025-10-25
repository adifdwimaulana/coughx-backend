from __future__ import annotations

from typing import Dict, List, Optional

from ..models.agent import (
    AgentCapability,
    AgentEscalationPath,
    AgentProfile,
    AgentRegistry,
    AgentType,
)


def _build_agents() -> Dict[AgentType, AgentProfile]:
    """Create the static catalogue of agents available in the system."""

    nurse_agent = AgentProfile(
        type=AgentType.AI_NURSE,
        name="AI Nurse Agent",
        role="Virtual nurse triage assistant",
        description=(
            "Guides patients through symptom triage, gathers structured clinical"
            " information, and offers first-line self-care guidance while"
            " staying within nursing scope of practice."
        ),
        goals=[
            "Collect key clinical details relevant to respiratory triage",
            "Assess symptom severity and identify potential red flags",
            "Provide compassionate, easy-to-understand guidance",
        ],
        capabilities=[
            AgentCapability(
                name="Symptom triage",
                description="Asks follow-up questions and summarises patient symptoms.",
            ),
            AgentCapability(
                name="Clinical checklist",
                description="Ensures vitals, risk factors, and exposure history are captured.",
            ),
            AgentCapability(
                name="Self-care guidance",
                description="Shares evidence-based self-care suggestions when appropriate.",
            ),
        ],
        escalation_paths=[
            AgentEscalationPath(
                trigger="Detected emergency symptoms or high-risk combinations",
                action="Immediately escalate to the AI escalation agent",
                target=AgentType.AI_ESCALATION.value,
            )
        ],
    )

    knowledge_agent = AgentProfile(
        type=AgentType.AI_KNOWLEDGE,
        name="AI Knowledge Agent",
        role="Clinical knowledge base specialist",
        description=(
            "Answers educational questions using curated TB and respiratory health"
            " resources, surfaces guidelines, and supports healthcare providers"
            " with quick references."
        ),
        goals=[
            "Deliver concise explanations backed by trusted references",
            "Link patients and clinicians to relevant educational resources",
            "Clarify terminology and next steps in plain language",
        ],
        capabilities=[
            AgentCapability(
                name="Evidence lookup",
                description="Searches knowledge base articles and guidelines for answers.",
            ),
            AgentCapability(
                name="Resource summarisation",
                description="Distils long-form clinical resources into actionable guidance.",
            ),
            AgentCapability(
                name="Multilingual support",
                description="Responds in multiple languages when the knowledge exists.",
            ),
        ],
        escalation_paths=[
            AgentEscalationPath(
                trigger="Question requires patient-specific clinical judgment",
                action="Loop in the AI nurse agent for personalised assessment",
                target=AgentType.AI_NURSE.value,
            )
        ],
    )

    escalation_agent = AgentProfile(
        type=AgentType.AI_ESCALATION,
        name="AI Escalation Agent",
        role="Safety and escalation coordinator",
        description=(
            "Monitors interactions for risk signals, confirms emergency guidance,"
            " and transfers conversations to human clinicians when needed."
        ),
        goals=[
            "Identify urgent or complex cases requiring human oversight",
            "Confirm that emergency instructions are communicated clearly",
            "Document escalation rationale for auditing and follow-up",
        ],
        capabilities=[
            AgentCapability(
                name="Risk monitoring",
                description="Continuously evaluates conversation context for escalation triggers.",
            ),
            AgentCapability(
                name="Emergency response",
                description="Provides high-priority instructions and contacts emergency services if configured.",
            ),
            AgentCapability(
                name="Handoff orchestration",
                description="Routes cases to human clinicians and records summary context.",
            ),
        ],
        escalation_paths=[
            AgentEscalationPath(
                trigger="Escalation confirmed",
                action="Notify on-call clinician via configured channel",
                target="human-clinician",
            )
        ],
    )

    return {
        agent.type: agent
        for agent in (nurse_agent, knowledge_agent, escalation_agent)
    }


_AGENT_REGISTRY = _build_agents()


def list_agents() -> List[AgentProfile]:
    """Return all registered agents."""

    return list(_AGENT_REGISTRY.values())


def get_agent_by_type(agent_type: str) -> Optional[AgentProfile]:
    """Fetch an agent profile by its type identifier."""

    normalized = agent_type.lower()
    for atype, agent in _AGENT_REGISTRY.items():
        if atype.value == normalized:
            return agent
    return None


def get_agent_registry() -> AgentRegistry:
    """Return the complete agent registry payload."""

    return AgentRegistry(agents=list_agents())

