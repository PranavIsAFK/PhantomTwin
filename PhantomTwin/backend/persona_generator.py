import os
import random
import json
from typing import Dict, Any
from openai import OpenAI

# Initialize OpenAI client if API key is available
client = OpenAI(api_key=os.getenv('OPENAI_API_KEY')) if os.getenv('OPENAI_API_KEY') else None

# Expanded mock data pools for variety
FIRST_NAMES = [
    'Alex', 'Jordan', 'Taylor', 'Morgan', 'Casey', 'Riley', 'Jamie', 'Quinn',
    'Avery', 'Cameron', 'Dakota', 'Emerson', 'Finley', 'Harper', 'Kelly', 'Logan',
    'Madison', 'Noah', 'Oliver', 'Peyton', 'Reese', 'Sawyer', 'Skylar', 'Sydney'
]

LAST_NAMES = [
    'Johnson', 'Smith', 'Williams', 'Brown', 'Jones', 'Garcia', 'Miller', 'Davis',
    'Rodriguez', 'Martinez', 'Hernandez', 'Lopez', 'Gonzalez', 'Wilson', 'Anderson',
    'Thomas', 'Taylor', 'Moore', 'Jackson', 'Martin', 'Lee', 'Perez', 'Thompson',
    'White', 'Harris', 'Sanchez', 'Clark', 'Ramirez', 'Lewis', 'Robinson'
]

EMAIL_DOMAINS = [
    'gmail.com', 'yahoo.com', 'outlook.com', 'hotmail.com', 'protonmail.com',
    'icloud.com', 'mail.com', 'zoho.com'
]

OCCUPATIONS = [
    'Software Engineer', 'Teacher', 'Nurse', 'Marketing Manager', 'Graphic Designer',
    'Data Analyst', 'Sales Representative', 'Project Manager', 'Accountant', 'HR Specialist',
    'Web Developer', 'Content Writer', 'Social Media Manager', 'Business Analyst',
    'Financial Advisor', 'Consultant', 'Research Scientist', 'Product Designer',
    'Customer Success Manager', 'Operations Coordinator', 'Entrepreneur', 'Freelancer'
]

LOCATIONS = [
    'New York City', 'Los Angeles', 'Chicago', 'Houston', 'Phoenix', 'Philadelphia',
    'San Antonio', 'San Diego', 'Dallas', 'San Jose', 'Austin', 'Seattle', 'Denver',
    'Boston', 'Portland', 'Miami', 'Atlanta', 'Minneapolis', 'Detroit', 'Las Vegas'
]

PERSONALITY_TRAAIT_PAIRS = [
    ('Curious', 'cautious'), ('Friendly', 'skeptical'), ('Professional', 'reserved'),
    ('Outgoing', 'thoughtful'), ('Analytical', 'creative'), ('Empathetic', 'logical'),
    ('Enthusiastic', 'pragmatic'), ('Confident', 'humble'), ('Patient', 'detail-oriented'),
    ('Adventurous', 'methodical'), ('Optimistic', 'realistic'), ('Charismatic', 'introspective')
]

COMMUNICATION_STYLES = [
    'Polite and formal', 'Casual and engaging', 'Direct and concise',
    'Warm and expressive', 'Technical and precise', 'Friendly and humorous',
    'Professional and courteous', 'Relaxed and conversational', 'Energetic and enthusiastic',
    'Calm and measured', 'Detailed and thorough', 'Quick and efficient'
]

INTERESTS = [
    'technology', 'reading', 'traveling', 'cooking', 'fitness', 'music', 'photography',
    'gaming', 'art', 'sports', 'gardening', 'writing', 'movies', 'hiking', 'volunteering'
]

def generate_email(name: str) -> str:
    """Generate realistic email from name."""
    domains = random.choice(EMAIL_DOMAINS)
    variations = [
        f"{name.lower().replace(' ', '.')}@{domains}",
        f"{name.lower().split()[0][0]}{name.lower().split()[-1]}@{domains}",
        f"{name.lower().replace(' ', '')}{random.randint(1, 99)}@{domains}"
    ]
    return random.choice(variations)

def generate_background(occupation: str, location: str) -> str:
    """Generate detailed background description."""
    templates = [
        f"{occupation} from {location} with a passion for innovation",
        f"Working as a {occupation} in {location}, enjoys work-life balance",
        f"Experienced {occupation} based in {location}, always learning new things",
        f"{occupation} living in {location}, loves exploring the city",
        f"Dedicated professional working as {occupation} in {location} area",
        f"{occupation} who recently moved to {location} for career opportunities"
    ]
    return random.choice(templates)

# Mock generator for fallback (deterministic for testing)
def mock_generate_persona():
    """Generate diverse synthetic persona without LLM."""
    first_name = random.choice(FIRST_NAMES)
    last_name = random.choice(LAST_NAMES)
    full_name = f"{first_name} {last_name}"
    
    occupation = random.choice(OCCUPATIONS)
    location = random.choice(LOCATIONS)
    traits_pair = random.choice(PERSONALITY_TRAAIT_PAIRS)
    style = random.choice(COMMUNICATION_STYLES)
    
    # Add some interests
    num_interests = random.randint(1, 3)
    selected_interests = random.sample(INTERESTS, num_interests)
    interests_text = ", ".join(selected_interests)
    
    return {
        'name': full_name,
        'email': generate_email(full_name),
        'traits': f"{traits_pair[0]}, {traits_pair[1]}",
        'style': style,
        'background': f"{generate_background(occupation, location)}. Interests: {interests_text}",
        'occupation': occupation,
        'location': location,
        'interests': selected_interests
    }

# Generate persona using LLM or mock
def generate_persona() -> dict:
    """Generate comprehensive persona using LLM or enhanced mock fallback."""
    if client:
        try:
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are creating a realistic synthetic digital persona for security research."},
                    {"role": "user", "content": "Generate a synthetic digital persona with name, email, occupation, location, personality traits (2 contrasting traits), communication style, background description (2-3 sentences), and 2-3 interests. Respond in valid JSON format only."}
                ],
                max_tokens=250,
                temperature=0.9,
                response_format={"type": "json_object"}
            )
            # Parse JSON response
            persona_data = json.loads(response.choices[0].message.content.strip())
            
            # Ensure all required fields exist
            required_fields = ['name', 'email', 'traits', 'style', 'background']
            for field in required_fields:
                if field not in persona_data:
                    persona_data[field] = mock_generate_persona()[field]
            
            return persona_data
        except Exception as e:
            print(f"OpenAI error: {e}. Falling back to mock.")
    
    # Fallback to enhanced mock generator
    return mock_generate_persona()
