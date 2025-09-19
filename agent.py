import os
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential
from azure.ai.agents.models import BingGroundingTool
from dotenv import load_dotenv

load_dotenv()

# Initialize project client
project_client = AIProjectClient(
    endpoint=os.environ["PROJECT_ENDPOINT"],
    credential=DefaultAzureCredential()
)

# Create Bing grounding tool
bing_tool = BingGroundingTool(connection_id=os.environ["BING_CONNECTION_NAME"])

with project_client:
    # Create an agent with Bing Search tool
    agent = project_client.agents.create_agent(
        model=os.environ.get("MODEL_DEPLOYMENT_NAME", "your model deployment name"),
        name="my-bing-agent", 
        instructions="""You are a helpful agent that uses Bing search to find current information.

IMPORTANT: Always include your sources in this exact format:
- Cite sources as: According to [Source Title] (URL), [information]...
- At the end, list all sources as:
Sources:
1. [Source Title] - [URL]
2. [Source Title] - [URL]

Make sure URLs are clearly visible and clickable.""",
        tools=bing_tool.definitions
    )

    print(f"Agent created: {agent.id}")

    thread = project_client.agents.threads.create()
    
    project_client.agents.messages.create(
        thread_id=thread.id,
        role="user",
        content="what is climate change?"
    )
    

    run = project_client.agents.runs.create_and_process(
        thread_id=thread.id,
        agent_id=agent.id
    )
    
    # print(f"Run status: {run.status}")
    

    messages = project_client.agents.messages.list(thread_id=thread.id)
    for message in messages:
        if message.role == "assistant":
            print(f"\nAssistant: {message.content}")
            
    # Optional cleanup - delete the agent
    cleanup = input("\nDelete agent? (y/N): ").lower().strip()
    if cleanup == 'y' or cleanup == 'yes':
        try:
            project_client.agents.delete_agent(agent.id)
            print(f"Agent {agent.id} deleted successfully")
        except Exception as e:
            print(f"Error deleting agent: {e}")