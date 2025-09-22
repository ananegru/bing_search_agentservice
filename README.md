# Bing Grounded Agent Kickstart

This repository provides a simple, production-ready template for building an AI agent that uses the Bing Search API via Azure AI Foundry's Agent Service. It is designed to help quickly get started with grounded search and source attribution in your own Azure environment.

## Features
- **Bing Search Integration**: Uses Bing Search API through Azure AI Foundry's BingGroundingTool
- **Agent Service**: Leverages Azure AI Foundry Agent Service for orchestrating LLM and tool use
- **Source Attribution**: Returns answers with clickable links and source titles, so users can see exactly where information came from
- **FastAPI Web UI**: Includes a ready-to-use FastAPI app with interactive Swagger docs for easy testing
- **Command-Line Support**: (Optional) Use the agent from the command line for quick prototyping

## Prerequisites
1. **Azure AI Foundry Project**
   - You must have access to an Azure AI Foundry project
   - Obtain your project endpoint URL (e.g., `https://<your-project>.eastus.inference.ai.azure.com`)
2. **Bing Search Connection**
   - Create a Bing Search connection in your Azure AI Foundry project
   - Note the full connection resource ID (e.g., `/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.ProjectAI/connections/<connection-name>`)
3. **Model Deployment**
   - Deploy a supported model (e.g., `gpt-4.o`) in your Foundry project
   - Note the deployment name
4. **Azure Authentication**
   - Ensure you are authenticated with Azure (e.g., using `az login`)
   - The code uses `DefaultAzureCredential` for seamless authentication

## Setup Instructions
1. **Clone the repository**
   ```sh
   git clone <this-repo-url>
   cd <repo-folder>
   ```
2. **Set up a virtual environment**
   
   Windows (PowerShell):
   ```powershell
   # Create a virtual environment
   python -m venv venv
   
   # Activate the virtual environment
   .\venv\Scripts\Activate.ps1
   ```

3. **Install dependencies**
   ```sh
   # Install required packages from requirements.txt
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   Create a `.env` file in the project root by copying the `.env.sample` file with the following env variables:
   ```env
   PROJECT_ENDPOINT=<your-foundry-project-endpoint>
   BING_CONNECTION_NAME=<your-bing-connection-resource-id>
   MODEL_DEPLOYMENT_NAME=<your-model-deployment-name>
   ```
4. **Run the FastAPI web server**
   ```sh
   python fast_api.py
   ```
   - Open your browser to [http://localhost:8000/docs](http://localhost:8000/docs) for interactive API docs

## Usage
- Use the `/ask` endpoint to submit a question
- The response will include:
  - The answer
  - A list of sources with clickable URLs showing exactly where the Bing Search API content was retrieved from

## Example Response
```json
{
   "question": "What is climate change?",
   "answer": "According to the United Nations (https://www.un.org), climate change refers to long-term shifts in temperatures and weather patterns, mainly caused by human activities such as burning fossil fuels.",
   "sources": "1. United Nations - https://www.un.org",
   "status": "completed"
}
```

## Notes
- This template is intended as a starting point for integrating Bing Search with Azure AI Foundry Agent Service.
- You can extend the agent logic, add more tools, or customize the FastAPI interface as needed.
- All answers are grounded in Bing Search results, and sources are always shown for transparency.

## License
MIT License
