from enum import Enum
from typing import List, Optional

from pydantic import BaseModel


class AgentType(str, Enum):
    AI_NURSE = "ai-nurse"
    AI_KNOWLEDGE = "ai-knowledge"
    AI_ESCALATION = "ai-escalation"


class AgentCapability(BaseModel):
    """Describes a single capability offered by an agent."""

    name: str
    description: str


class AgentEscalationPath(BaseModel):
    """Describes when and how an agent should escalate a conversation."""

    trigger: str
    action: str
    target: Optional[str] = None


class AgentProfile(BaseModel):
    """Metadata that fully describes an AI agent in the triage workflow."""

    type: AgentType
    name: str
    role: str
    description: str
    goals: List[str]
    capabilities: List[AgentCapability]
    escalation_paths: List[AgentEscalationPath] = []


class AgentRegistry(BaseModel):
    """Container object that aggregates all agent profiles."""

    agents: List[AgentProfile]

