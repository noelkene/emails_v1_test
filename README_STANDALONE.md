# Email Preview Generator - Cloud Run Version

A simplified standalone version of the email preview generator that uses Cloud Run instead of Vertex AI Agent Engine. This is a clean, simple deployment that's easier to test and maintain.

## Architecture

- **Agent Service** (FastAPI): Runs the `simple_preview_agent` on Cloud Run
- **Streamlit App**: Web UI that calls the agent service via HTTP

## Files

- `agent_service.py` - FastAPI service for the agent
- `streamlit_app_cloudrun.py` - Streamlit app that calls the agent service
- `Dockerfile.agent` - Docker image for the agent service
- `Dockerfile` - Docker image for the Streamlit app
- `requirements.txt` - Python dependencies
- `app/agents/simple_preview_agent.py` - The simplified agent
- `app/tools/census_tools.py` - Census API tools

## Local Testing

1. Start the agent service locally:
```bash
uvicorn agent_service:app --host 0.0.0.0 --port 8080
```

2. In another terminal, set the environment variable and run Streamlit:
```bash
export AGENT_SERVICE_URL=http://localhost:8080
streamlit run streamlit_app_cloudrun.py
```

## Deployment

### Deploy Agent Service

```bash
./deploy_agent_cloudrun.sh
```

This will:
1. Build the Docker image for the agent service
2. Deploy to Cloud Run
3. Output the service URL

### Deploy Streamlit App

1. Update `Dockerfile` to use `streamlit_app_cloudrun.py`
2. Build and deploy:
```bash
gcloud builds submit --tag gcr.io/YOUR_PROJECT/beo3-streamlit
gcloud run deploy beo3-streamlit \
  --image gcr.io/YOUR_PROJECT/beo3-streamlit \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars="AGENT_SERVICE_URL=https://YOUR_AGENT_SERVICE_URL"
```

## Environment Variables

- `AGENT_SERVICE_URL` - URL of the deployed agent service (for Streamlit app)
- `GOOGLE_CLOUD_PROJECT` - Your GCP project ID
- `LOCATION` - GCP region (default: us-central1)

## How It Works

1. User fills out form in Streamlit app
2. Streamlit app sends POST request to agent service `/generate-preview` endpoint
3. Agent service runs `simple_preview_agent` with the provided data
4. Agent service returns JSON with `email_subject` and `email_body`
5. Streamlit app displays the result

## Benefits Over Agent Engine

- ✅ Simpler: Standard HTTP/REST API
- ✅ Easier to test: Works exactly the same locally and in production
- ✅ Full control: Customize endpoints and error handling
- ✅ Predictable: No Agent Engine API quirks or session management complexity

