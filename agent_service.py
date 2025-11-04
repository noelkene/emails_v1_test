"""FastAPI service for the preview agent - deployable to Cloud Run."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from app.agents.simple_preview_agent import simple_preview_agent
from google.genai import types as genai_types
import uuid
import json
import logging
import os
import vertexai

# Initialize Vertex AI
PROJECT_ID = os.getenv("GOOGLE_CLOUD_PROJECT", "platinum-banner-303105")
LOCATION = os.getenv("LOCATION", "us-central1")
os.environ['GOOGLE_CLOUD_PROJECT'] = PROJECT_ID
os.environ['GOOGLE_CLOUD_LOCATION'] = LOCATION
os.environ['GOOGLE_GENAI_USE_VERTEXAI'] = 'True'
vertexai.init(project=PROJECT_ID, location=LOCATION)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Beo3 Agent Service")

# Enable CORS for Streamlit
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your Streamlit domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class PreviewRequest(BaseModel):
    customer_name: str
    customer_email: str
    zip_code: str
    city: str
    state: str
    age: int
    gender: str
    product_info: str
    prompt_customizations: str = ""


@app.post("/generate-preview")
async def generate_preview(request: PreviewRequest):
    """Generates a preview of the email using the simple_preview_agent."""
    try:
        payload = request.model_dump()
        
        # Create initial state
        initial_state = {
            "customer_name": payload.get("customer_name"),
            "customer_email": payload.get("customer_email"),
            "zip_code": payload.get("zip_code"),
            "city": payload.get("city"),
            "state": payload.get("state"),
            "age": payload.get("age"),
            "gender": payload.get("gender"),
            "prompt_customizations": payload.get("prompt_customizations", ""),
            "product_info": payload.get("product_info"),
        }
        
        logger.info(f"Generating preview for {payload.get('customer_name')}")
        
        # Create session service and session
        session_service = InMemorySessionService()
        session_id = f"session_{uuid.uuid4()}"
        
        await session_service.create_session(
            app_name="app", 
            user_id="preview_user", 
            session_id=session_id, 
            state=initial_state
        )
        
        # Create runner with simplified preview agent
        runner = Runner(
            agent=simple_preview_agent, 
            app_name="app", 
            session_service=session_service
        )
        
        # Trigger the workflow
        query_message = "A new event has been received. Start the workflow."
        
        # Collect all final responses, but only use the last one (from CopywriterAgent)
        final_responses = []
        async for event in runner.run_async(
            user_id="preview_user",
            session_id=session_id,
            new_message=genai_types.Content(
                role="user", parts=[genai_types.Part.from_text(text=query_message)]
            ),
        ):
            if event.is_final_response():
                final_text = event.content.parts[0].text if event.content.parts else None
                if final_text:
                    final_responses.append((event.author, final_text))
        
        # Use the last final response (from CopywriterAgent)
        full_response = final_responses[-1][1] if final_responses else ""
        logger.info(f"Received final response from: {final_responses[-1][0] if final_responses else 'N/A'}")
        
        # Extract JSON from the response - it might be embedded in text with ```json markers
        cleaned_response = full_response
        
        # Find the JSON block if it's wrapped in markdown
        if "```json" in cleaned_response:
            start = cleaned_response.find("```json") + 7
            end = cleaned_response.find("```", start)
            if end != -1:
                cleaned_response = cleaned_response[start:end].strip()
        elif "```" in cleaned_response:
            start = cleaned_response.find("```") + 3
            end = cleaned_response.find("```", start)
            if end != -1:
                cleaned_response = cleaned_response[start:end].strip()
        
        # If we still have a lot of text, try to find the JSON object
        if not cleaned_response.strip().startswith("{"):
            json_start = cleaned_response.find("{")
            json_end = cleaned_response.rfind("}") + 1
            if json_start != -1 and json_end > json_start:
                cleaned_response = cleaned_response[json_start:json_end]
        
        cleaned_response = cleaned_response.strip()
        
        # Parse the JSON
        response_json = json.loads(cleaned_response)
        
        return {
            "status": "success",
            "preview": response_json
        }
    except Exception as e:
        logger.error(f"Error generating preview: {e}", exc_info=True)
        return {
            "status": "error",
            "error": str(e)
        }


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8080))
    uvicorn.run(app, host="0.0.0.0", port=port)

