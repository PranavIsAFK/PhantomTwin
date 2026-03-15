"""Test script for PhantomTwin API"""
import requests

BASE_URL = "http://127.0.0.1:8001"

print("=== Testing PhantomTwin API ===\n")

# Test 1: Health check
print("1. Testing health endpoint...")
try:
    response = requests.get(f"{BASE_URL}/health")
    print(f"   Status: {response.status_code}")
    print(f"   Response: {response.json()}\n")
except Exception as e:
    print(f"   Error: {e}\n")

# Test 2: Generate a persona
print("2. Generating new persona...")
try:
    response = requests.post(f"{BASE_URL}/generate_persona")
    print(f"   Status: {response.status_code}")
    persona = response.json()
    print(f"   Name: {persona.get('name', 'N/A')}")
    print(f"   Email: {persona.get('email', 'N/A')}")
    print(f"   Traits: {persona.get('traits', 'N/A')}")
    print(f"   Persona ID: {persona.get('persona_id')}\n")
    persona_id = persona.get('persona_id')
except Exception as e:
    print(f"   Error: {e}\n")
    persona_id = None

if persona_id:
    # Test 3: Get all personas
    print("3. Getting all personas...")
    try:
        response = requests.get(f"{BASE_URL}/personas")
        print(f"   Status: {response.status_code}")
        personas = response.json()
        print(f"   Total personas: {len(personas)}\n")
    except Exception as e:
        print(f"   Error: {e}\n")

    # Test 4: Send a suspicious message
    print("4. Testing threat detection with suspicious message...")
    test_message = "URGENT! Click this link bit.ly/scam123 to verify your bank account and password immediately or your account will be suspended!"
    
    try:
        response = requests.post(
            f"{BASE_URL}/interact",
            params={"persona_id": persona_id, "message": test_message}
        )
        print(f"   Status: {response.status_code}")
        data = response.json()
        print(f"   AI Response: {data['ai_response'][:100]}...")
        print(f"   Risk Level: {data['analysis']['risk']}")
        print(f"   Threat Score: {data['analysis']['score']}/10")
        print(f"   Threats Detected: {len(data['analysis']['threats'])}")
        for threat in data['analysis']['threats']:
            print(f"      - {threat}")
        print(f"   Categories: {', '.join(data['analysis']['categories'])}\n")
    except Exception as e:
        print(f"   Error: {e}\n")

    # Test 5: Get conversation log
    print("5. Getting conversation log...")
    try:
        response = requests.get(f"{BASE_URL}/conversations/{persona_id}")
        print(f"   Status: {response.status_code}")
        logs = response.json()
        print(f"   Total conversations: {len(logs)}\n")
    except Exception as e:
        print(f"   Error: {e}\n")

# Test 6: Test input validation
print("6. Testing input validation (empty message)...")
try:
    response = requests.post(
        f"{BASE_URL}/interact",
        params={"persona_id": 1, "message": ""}
    )
    print(f"   Status: {response.status_code}")
    print(f"   Expected 400 error: {response.status_code == 400}\n")
except Exception as e:
    print(f"   Error: {e}\n")

print("=== Tests Complete ===")
