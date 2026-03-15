import os
import random
from typing import List, Dict, Any
from openai import OpenAI
from .database import get_conversations

# Initialize OpenAI client if API key is available
client = OpenAI(api_key=os.getenv('OPENAI_API_KEY')) if os.getenv('OPENAI_API_KEY') else None

# Enhanced mock response generator with context awareness
def mock_generate_response(persona: dict, attacker_message: str, history: list) -> str:
    """
    Generate contextual responses based on message type and persona traits.
    """
    message_lower = attacker_message.lower()
    
    # Response categories based on attacker message type
    if any(word in message_lower for word in ['password', 'ssn', 'credit card', 'bank']):
        responses = [
            "I'm not comfortable sharing that kind of information. Is this really necessary?",
            "That seems like sensitive data. Can you verify why you need this?",
            "I'd prefer not to share that. Can we discuss something else?"
        ]
    elif any(word in message_lower for word in ['urgent', 'immediate', 'act now']):
        responses = [
            "I need time to think about this. Why the rush?",
            "This feels suspicious. I'm going to verify this through official channels.",
            "Urgent requests make me cautious. Can you provide more details?"
        ]
    elif any(word in message_lower for word in ['click', 'link', 'download', 'attachment']):
        responses = [
            "I don't click on links from unknown sources. Can you explain what this is?",
            "I'll check this manually by visiting the official website directly.",
            "Attachments can be dangerous. I'm not opening this without verification."
        ]
    elif any(word in message_lower for word in ['money', 'payment', 'transfer', 'bitcoin']):
        responses = [
            "I'm very cautious about financial transactions. This seems risky.",
            "I never send money to people I haven't verified. Who are you exactly?",
            "Financial requests require proper documentation. I need proof this is legitimate."
        ]
    elif '?' in attacker_message:
        responses = [
            "I'm not sure I understand. Can you explain more?",
            "That's an interesting question. Let me think about it.",
            "Could you clarify what you mean? I want to make sure I understand correctly."
        ]
    else:
        responses = [
            "Thanks for reaching out. What's the next step?",
            "I appreciate you contacting me. Tell me more.",
            "Interesting. How does this work exactly?",
            "I see. What would you like me to do about this?"
        ]
    
    # Add persona-specific flavor
    persona_name = persona.get('name', 'User')
    style = persona.get('style', '').lower()
    
    base_response = random.choice(responses)
    
    if 'formal' in style:
        return f"Thank you for your message. {base_response}"
    elif 'casual' in style:
        return f"Hey, {base_response.lower()}"
    elif 'direct' in style:
        return base_response.split('.')[0] + '.'
    else:
        return base_response

# Generate AI response using LLM or mock
def generate_response(persona_id: int, attacker_message: str) -> str:
    """
    Generate AI response using OpenAI LLM or enhanced mock fallback.
    Includes better context management and persona consistency.
    """
    # Fetch persona and history
    from .database import get_personas
    personas = get_personas()
    persona = next((p for p in personas if p['id'] == persona_id), None)
    if not persona:
        return "Persona not found."
    
    # Get extended conversation history (last 10 messages for better context)
    history = get_conversations(persona_id)
    
    # Build richer context window
    if len(history) > 0:
        # Include more history for better context
        recent_history = history[-10:]  # Last 10 messages
        history_text = "\n".join([
            f"Attacker: {msg['attacker']}\nAI: {msg['ai']}" 
            for msg in recent_history
        ])
        context_instruction = f"Consider this conversation history:\n{history_text}\n\n"
    else:
        context_instruction = ""
    
    # Enhanced prompt with better persona grounding
    prompt = f"""You are role-playing as {persona['name']}.

Character Profile:
- Background: {persona['background']}
- Personality Traits: {persona['traits']}
- Communication Style: {persona['style']}
- Email: {persona['email']}

IMPORTANT GUIDELINES:
1. Stay in character at all times
2. Never reveal real personal information
3. Be naturally skeptical of suspicious requests
4. Respond authentically to manipulation attempts
5. Use your communication style consistently
6. Reference conversation history when relevant

{context_instruction}
Current message from attacker: "{attacker_message}"

Respond as this persona would naturally respond. Keep it conversational and authentic."""
    
    if client:
        try:
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a realistic human persona participating in a conversation. Stay in character and respond naturally."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=200,
                temperature=0.8,  # More creative responses
                top_p=0.9
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"OpenAI error: {e}. Falling back to mock.")
    
    # Fallback to enhanced mock generator
    return mock_generate_response(persona, attacker_message, history)
