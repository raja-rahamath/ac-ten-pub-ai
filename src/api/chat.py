from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List
import uuid
import httpx

from src.config import settings
from src.core.agent import TenantPublicAgent

router = APIRouter()

# In-memory session storage (use Redis in production)
sessions: dict = {}


class ChatMessage(BaseModel):
    role: str  # "user" or "assistant"
    content: str


class ChatRequest(BaseModel):
    tenant_short_code: str  # e.g., "fixit"
    session_id: Optional[str] = None
    message: str
    language: str = "en"


class ChatResponse(BaseModel):
    session_id: str
    message: str
    tenant_name: Optional[str] = None


class TenantInfo(BaseModel):
    short_code: str
    company_name: str
    industry: str
    services: List[str] = []
    business_hours: str = "Mon-Fri 9AM-6PM"
    contact_email: Optional[str] = None
    contact_phone: Optional[str] = None


async def get_tenant_info(short_code: str) -> Optional[TenantInfo]:
    """Fetch tenant info from Product Admin API or cache."""
    # For now, return mock data. In production, fetch from Product API.
    tenant_configs = {
        "fixit": TenantInfo(
            short_code="fixit",
            company_name="FixItPro Services",
            industry="Property Maintenance",
            services=[
                "Plumbing repairs and installation",
                "Electrical services",
                "HVAC maintenance and repair",
                "General home repairs",
                "Emergency services 24/7",
            ],
            business_hours="Mon-Sat 8AM-8PM, Emergency: 24/7",
            contact_email="support@fixitpro.com",
            contact_phone="+1-555-0100",
        ),
        "demo": TenantInfo(
            short_code="demo",
            company_name="Demo Company",
            industry="General Services",
            services=["Service A", "Service B", "Service C"],
            business_hours="Mon-Fri 9AM-5PM",
            contact_email="demo@example.com",
            contact_phone="+1-555-0000",
        ),
    }
    return tenant_configs.get(short_code)


@router.post("/", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Handle public chat for tenant landing page."""

    # Get or create session
    session_id = request.session_id or str(uuid.uuid4())

    if session_id not in sessions:
        sessions[session_id] = {
            "messages": [],
            "tenant_short_code": request.tenant_short_code,
            "language": request.language,
        }

    session = sessions[session_id]

    # Get tenant info
    tenant_info = await get_tenant_info(request.tenant_short_code)
    if not tenant_info:
        raise HTTPException(status_code=404, detail="Tenant not found")

    # Add user message to history
    session["messages"].append({
        "role": "user",
        "content": request.message,
    })

    # Create agent and get response
    agent = TenantPublicAgent(
        tenant_info=tenant_info,
        language=request.language,
    )

    response = await agent.chat(
        messages=session["messages"],
        user_message=request.message,
    )

    # Add assistant response to history
    session["messages"].append({
        "role": "assistant",
        "content": response,
    })

    return ChatResponse(
        session_id=session_id,
        message=response,
        tenant_name=tenant_info.company_name,
    )


@router.get("/session/{session_id}")
async def get_session(session_id: str):
    """Get chat session history."""
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")

    return {
        "session_id": session_id,
        "messages": sessions[session_id]["messages"],
    }


@router.delete("/session/{session_id}")
async def clear_session(session_id: str):
    """Clear chat session."""
    if session_id in sessions:
        del sessions[session_id]
    return {"success": True}
