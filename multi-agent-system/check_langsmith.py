import os
from dotenv import load_dotenv
from langsmith import Client

load_dotenv(override=True)

key = os.getenv("LANGSMITH_API_KEY")

print("Python environment:", os.sys.executable)
print("API key loaded:", bool(key))
print("API key type:", key[:8] if key else "Missing")
print("Tracing:", os.getenv("LANGSMITH_TRACING"))
print("Endpoint:", os.getenv("LANGSMITH_ENDPOINT"))
print("Workspace ID configured:", bool(os.getenv("LANGSMITH_WORKSPACE_ID")))

client = Client()

try:
    projects = list(client.list_projects(limit=3))
    print("Authentication successful!")

    for project in projects:
        print(project.name)

except Exception as e:
    print("Authentication failed:", repr(e))