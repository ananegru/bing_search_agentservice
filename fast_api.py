import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential,  AzureCliCredential
from azure.ai.agents.models import BingGroundingTool
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(
    title="Bing Grounded Agent API",
    description="Ask questions and get answers with source citations from Bing search",
    version="1.0.0"
)

class Question(BaseModel):
    question: str

class Answer(BaseModel):
    question: str
    answer: str
    sources: str
    status: str

class BingAgent:
    def __init__(self):
        self.project_endpoint = os.getenv("PROJECT_ENDPOINT")
        self.bing_connection_id = os.getenv("BING_CONNECTION_NAME")
        self.model_name = os.getenv("MODEL_DEPLOYMENT_NAME")
        self.credential =  AzureCliCredential()
    
    def ask_question(self, question: str):
        with AIProjectClient(endpoint=self.project_endpoint, credential=self.credential) as client:
            # Create Bing tool and agent
            bing_tool = BingGroundingTool(connection_id=self.bing_connection_id)
            
            agent = client.agents.create_agent(
                model=self.model_name,
                name="api-bing-agent",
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
            
            # Create thread and run
            thread = client.agents.threads.create()
            client.agents.messages.create(
                thread_id=thread.id,
                role="user",
                content=question
            )
            
            run = client.agents.runs.create_and_process(
                thread_id=thread.id,
                agent_id=agent.id
            )
            
            # Get response
            messages = client.agents.messages.list(thread_id=thread.id)
            
            for message in messages:
                if message.role == "assistant":
                    # Extract text content
                    content = self._extract_content(message.content)
                    answer, sources = self._split_content(content)
                    
                    # Cleanup agent
                    try:
                        client.agents.delete_agent(agent.id)
                    except:
                        pass
                        
                    return Answer(
                        question=question,
                        answer=answer,
                        sources=sources,
                        status=str(run.status)
                    )
            
            raise HTTPException(status_code=500, detail=f"No response received. Status: {run.status}")
    
    def _extract_content(self, message_content):
        """Extract text from message content structure"""
        if isinstance(message_content, list):
            content = ""
            for item in message_content:
                if isinstance(item, dict) and item.get('type') == 'text':
                    text_data = item.get('text', {})
                    if isinstance(text_data, dict):
                        content += text_data.get('value', '')
                    else:
                        content += str(text_data)
            return content
        return str(message_content)
    
    def _split_content(self, content):
        """Split content into answer and sources"""
        answer = content
        sources = ""
        
        # Split on Sources:
        if "\nSources:" in content:
            parts = content.split("\nSources:", 1)
            answer = parts[0].strip()
            sources = parts[1].strip() if len(parts) > 1 else ""
        elif "Sources:" in content:
            parts = content.split("Sources:", 1)
            answer = parts[0].strip()
            sources = parts[1].strip() if len(parts) > 1 else ""
        
        return answer, sources

# Initialize agent
agent = BingAgent()

@app.get("/")
async def root():
    return {"message": "Bing Grounded Agent API", "docs": "/docs"}

@app.post("/ask", response_model=Answer)
async def ask_question(question: Question):
    """
    Ask a question and get an answer with source citations
    
    - **question**: Your question to ask the agent
    
    Returns the answer with sources from Bing search
    """
    try:
        if not question.question.strip():
            raise HTTPException(status_code=400, detail="Question cannot be empty")
        
        result = agent.ask_question(question.question)
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    print("Starting Bing Agent FastAPI...")
    print("Interactive docs: http://localhost:8000/docs")
    print("ReDoc: http://localhost:8000/redoc")
    uvicorn.run(app, host="0.0.0.0", port=8000)