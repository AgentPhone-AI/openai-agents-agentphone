"""AgentPhone tools for OpenAI Agents SDK."""

from __future__ import annotations

import dataclasses
import json
from typing import Any, Optional

from agents import function_tool


def _make_client(api_key: str | None = None) -> Any:
    from agentphone import AgentPhone
    return AgentPhone(api_key=api_key) if api_key else AgentPhone()


def _to_plain(obj: Any) -> Any:
    """json.dumps fallback: SDK models are dataclasses, often nested in lists."""
    if dataclasses.is_dataclass(obj) and not isinstance(obj, type):
        return dataclasses.asdict(obj)
    if hasattr(obj, "model_dump"):
        return obj.model_dump()
    if hasattr(obj, "__dict__"):
        return obj.__dict__
    return str(obj)


def _serialize(obj: Any) -> str:
    return json.dumps(obj, default=_to_plain)


_client: Any = None


def _get_client() -> Any:
    global _client
    if _client is None:
        _client = _make_client()
    return _client


def configure(api_key: str) -> None:
    """Set the API key for all AgentPhone tools."""
    global _client
    _client = _make_client(api_key)


@function_tool
def agentphone_send_sms(number_id: str, to_number: str, body: str) -> str:
    """Send an SMS text message from one of your agent's phone numbers.

    Args:
        number_id: The ID of the phone number to send from.
        to_number: The recipient phone number in E.164 format (e.g. +14155551234).
        body: The text message body to send.
    """
    client = _get_client()
    result = client.messages.send(number_id=number_id, to_number=to_number, body=body)
    return _serialize(result)


@function_tool
def agentphone_make_call(
    agent_id: str,
    to_number: str,
    topic: str,
    initial_greeting: Optional[str] = None,
) -> str:
    """Make an outbound AI-powered phone call. The agent will have an autonomous conversation about the given topic.

    Args:
        agent_id: The ID of the agent to make the call.
        to_number: The phone number to call in E.164 format (e.g. +14155551234).
        topic: The topic or purpose of the call. The AI agent will converse about this topic.
        initial_greeting: Optional greeting the agent says when the call connects.
    """
    client = _get_client()
    result = client.calls.make_conversation(
        agent_id=agent_id,
        to_number=to_number,
        topic=topic,
        initial_greeting=initial_greeting,
    )
    return _serialize(result)


@function_tool
def agentphone_get_transcript(call_id: str) -> str:
    """Get the full transcript of a completed phone call.

    Args:
        call_id: The ID of the call to get the transcript for.
    """
    client = _get_client()
    result = client.calls.get_transcript(call_id=call_id)
    return _serialize(result)


@function_tool
def agentphone_list_calls(
    limit: int = 20,
    status: Optional[str] = None,
    direction: Optional[str] = None,
) -> str:
    """List recent phone calls with optional filters.

    Args:
        limit: Maximum number of calls to return.
        status: Filter by status: 'completed', 'in-progress', or 'failed'.
        direction: Filter by direction: 'inbound' or 'outbound'.
    """
    client = _get_client()
    result = client.calls.list(limit=limit, status=status, direction=direction)
    return _serialize(result)


@function_tool
def agentphone_list_conversations(limit: int = 20) -> str:
    """List recent SMS conversation threads sorted by most recent activity.

    Args:
        limit: Maximum number of conversations to return.
    """
    client = _get_client()
    result = client.conversations.list(limit=limit)
    return _serialize(result)


@function_tool
def agentphone_get_conversation(
    conversation_id: str, message_limit: int = 50
) -> str:
    """Get a specific SMS conversation including its recent messages.

    Args:
        conversation_id: The ID of the conversation to retrieve.
        message_limit: Maximum number of messages to include.
    """
    client = _get_client()
    result = client.conversations.get(
        conversation_id=conversation_id, message_limit=message_limit
    )
    return _serialize(result)


@function_tool
def agentphone_buy_number(
    country: str,
    area_code: Optional[str] = None,
    agent_id: Optional[str] = None,
) -> str:
    """Buy a new SMS-enabled phone number.

    Args:
        country: Two-letter country code (e.g. 'US', 'CA', 'GB').
        area_code: Preferred area code (US/CA only, e.g. '415').
        agent_id: Optional agent ID to attach the number to immediately.
    """
    client = _get_client()
    result = client.numbers.buy(country=country, area_code=area_code, agent_id=agent_id)
    return _serialize(result)


@function_tool
def agentphone_list_numbers(limit: int = 20) -> str:
    """List all phone numbers associated with the account.

    Args:
        limit: Maximum number of phone numbers to return.
    """
    client = _get_client()
    result = client.numbers.list(limit=limit)
    return _serialize(result)


@function_tool
def agentphone_create_agent(
    name: str,
    description: Optional[str] = None,
    system_prompt: Optional[str] = None,
    voice: Optional[str] = None,
    voice_mode: Optional[str] = None,
) -> str:
    """Create a new AI phone agent that can make and receive calls.

    Args:
        name: Name for the agent.
        description: Description of the agent's purpose.
        system_prompt: System prompt for the agent when using hosted voice mode.
        voice: Voice to use (e.g. 'alloy', 'nova', 'echo', 'shimmer').
        voice_mode: Voice mode: 'webhook' (default) or 'hosted'.
    """
    client = _get_client()
    kwargs: dict[str, Any] = {"name": name}
    if description is not None:
        kwargs["description"] = description
    if system_prompt is not None:
        kwargs["system_prompt"] = system_prompt
    if voice is not None:
        kwargs["voice"] = voice
    if voice_mode is not None:
        kwargs["voice_mode"] = voice_mode
    result = client.agents.create(**kwargs)
    return _serialize(result)


@function_tool
def agentphone_list_agents(limit: int = 20) -> str:
    """List all AI phone agents associated with the account.

    Args:
        limit: Maximum number of agents to return.
    """
    client = _get_client()
    result = client.agents.list(limit=limit)
    return _serialize(result)


@function_tool
def agentphone_create_contact(
    phone_number: str,
    name: str,
    email: Optional[str] = None,
    notes: Optional[str] = None,
) -> str:
    """Create a new contact with a phone number and name.

    Args:
        phone_number: Contact phone number in E.164 format (e.g. +14155551234).
        name: Contact name.
        email: Contact email address.
        notes: Notes about the contact.
    """
    client = _get_client()
    result = client.contacts.create(
        phone_number=phone_number, name=name, email=email, notes=notes
    )
    return _serialize(result)


@function_tool
def agentphone_list_contacts(
    search: Optional[str] = None, limit: int = 50
) -> str:
    """List contacts. Optionally search by name or phone number.

    Args:
        search: Search filter by name or phone number.
        limit: Maximum number of contacts to return.
    """
    client = _get_client()
    result = client.contacts.list(search=search, limit=limit)
    return _serialize(result)


ALL_TOOLS = {
    "send_sms": agentphone_send_sms,
    "make_call": agentphone_make_call,
    "get_transcript": agentphone_get_transcript,
    "list_calls": agentphone_list_calls,
    "list_conversations": agentphone_list_conversations,
    "get_conversation": agentphone_get_conversation,
    "buy_number": agentphone_buy_number,
    "list_numbers": agentphone_list_numbers,
    "create_agent": agentphone_create_agent,
    "list_agents": agentphone_list_agents,
    "create_contact": agentphone_create_contact,
    "list_contacts": agentphone_list_contacts,
}


def get_tools(selected: list[str] | None = None) -> list:
    """Return AgentPhone tools, optionally filtered.

    Args:
        selected: List of tool names to include. If None, all tools are returned.
            Available: send_sms, make_call, get_transcript, list_calls,
            list_conversations, get_conversation, buy_number, list_numbers,
            create_agent, list_agents, create_contact, list_contacts.
    """
    if selected is not None:
        unknown = set(selected) - set(ALL_TOOLS.keys())
        if unknown:
            raise ValueError(
                f"Unknown tools: {unknown}. Available: {sorted(ALL_TOOLS.keys())}"
            )
        return [ALL_TOOLS[name] for name in selected]
    return list(ALL_TOOLS.values())
