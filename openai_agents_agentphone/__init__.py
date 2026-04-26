"""AgentPhone tools for OpenAI Agents SDK — telephony for AI agents."""

from openai_agents_agentphone.tools import (
    agentphone_buy_number,
    agentphone_create_agent,
    agentphone_create_contact,
    agentphone_get_conversation,
    agentphone_get_transcript,
    agentphone_list_agents,
    agentphone_list_calls,
    agentphone_list_contacts,
    agentphone_list_conversations,
    agentphone_list_numbers,
    agentphone_make_call,
    agentphone_send_sms,
    configure,
    get_tools,
)

__version__ = "0.1.0"

__all__ = [
    "configure",
    "get_tools",
    "agentphone_send_sms",
    "agentphone_make_call",
    "agentphone_get_transcript",
    "agentphone_list_calls",
    "agentphone_list_conversations",
    "agentphone_get_conversation",
    "agentphone_buy_number",
    "agentphone_list_numbers",
    "agentphone_create_agent",
    "agentphone_list_agents",
    "agentphone_create_contact",
    "agentphone_list_contacts",
]
