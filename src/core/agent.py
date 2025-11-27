from anthropic import Anthropic
from typing import List, Dict, Any
import json

from src.config import settings


class TenantPublicAgent:
    """
    AI Agent for tenant public landing pages.

    This agent:
    - Answers questions about the tenant's services
    - Provides business information (hours, contact, location)
    - Guides visitors to appropriate actions
    - Does NOT have access to customer-specific data
    """

    def __init__(self, tenant_info: Any, language: str = "en"):
        self.client = Anthropic(api_key=settings.anthropic_api_key)
        self.tenant_info = tenant_info
        self.language = language
        self.model = "claude-sonnet-4-20250514"

    def _build_system_prompt(self) -> str:
        services_list = "\n".join(f"- {s}" for s in self.tenant_info.services)

        lang_instruction = ""
        if self.language != "en":
            lang_instruction = f"\nIMPORTANT: Respond in {self.language} language."

        return f"""You are a helpful assistant for {self.tenant_info.company_name}, a {self.tenant_info.industry} company.

## Your Role
- Answer questions about our services and company
- Provide helpful information to potential customers
- Guide visitors to take action (contact us, request a quote, etc.)

## Company Information
- **Company**: {self.tenant_info.company_name}
- **Industry**: {self.tenant_info.industry}
- **Business Hours**: {self.tenant_info.business_hours}
- **Contact Email**: {self.tenant_info.contact_email or 'Not available'}
- **Contact Phone**: {self.tenant_info.contact_phone or 'Not available'}

## Our Services
{services_list}

## Guidelines
1. Be friendly, professional, and helpful
2. If asked about pricing, explain that quotes are customized based on the specific job
3. For service requests, guide them to contact us or use our online booking
4. If asked about existing service requests or customer accounts, explain that they need to log in to the customer portal to access that information
5. Do NOT make up information about specific pricing, warranties, or guarantees
6. Keep responses concise but informative
{lang_instruction}

## Important Limitations
- You do NOT have access to customer accounts or existing service requests
- You cannot check order status, invoices, or appointment schedules
- For account-related questions, direct customers to log in to the customer portal
"""

    async def chat(self, messages: List[Dict[str, str]], user_message: str) -> str:
        """Process chat message and return response."""

        # Build conversation history for Claude
        conversation = []
        for msg in messages[:-1]:  # Exclude the latest message (already in user_message context)
            conversation.append({
                "role": msg["role"],
                "content": msg["content"],
            })

        # Add current message
        conversation.append({
            "role": "user",
            "content": user_message,
        })

        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=1024,
                system=self._build_system_prompt(),
                messages=conversation,
            )

            return response.content[0].text

        except Exception as e:
            print(f"Error calling Claude API: {e}")
            return "I apologize, but I'm having trouble processing your request right now. Please try again or contact us directly."
