#!/bin/bash
# Script to deploy Streamlit app V2 that uses the new agent service

set -e

PROJECT_ID="platinum-banner-303105"
LOCATION="us-central1"
SERVICE_NAME="beo3-streamlit-v2"
AGENT_SERVICE_URL="https://beo3-agent-service-v2-h6cosg3a7a-uc.a.run.app"

echo "🚀 Deploying Streamlit App V2 to Cloud Run..."
echo ""

IMAGE_NAME="gcr.io/${PROJECT_ID}/${SERVICE_NAME}"

# Build the Docker image (make sure we're using the Streamlit Dockerfile)
echo "📦 Building Docker image..."
# Temporarily rename Dockerfile.agent if it exists to avoid confusion
mv Dockerfile.agent Dockerfile.agent.tmp 2>/dev/null || true
gcloud builds submit --tag ${IMAGE_NAME} --project=${PROJECT_ID}
# Restore Dockerfile.agent
mv Dockerfile.agent.tmp Dockerfile.agent 2>/dev/null || true

# Deploy to Cloud Run
echo "☁️ Deploying to Cloud Run..."
gcloud run deploy ${SERVICE_NAME} \
    --image ${IMAGE_NAME} \
    --platform managed \
    --region ${LOCATION} \
    --project ${PROJECT_ID} \
    --allow-unauthenticated \
    --memory 2Gi \
    --cpu 2 \
    --timeout 300 \
    --set-env-vars="AGENT_SERVICE_URL=${AGENT_SERVICE_URL}"

echo ""
echo "✅ Deployment complete!"
echo ""
echo "🔗 Your Streamlit app V2 is available at:"
STREAMLIT_URL=$(gcloud run services describe ${SERVICE_NAME} --region=${LOCATION} --project=${PROJECT_ID} --format='value(status.url)')
echo ${STREAMLIT_URL}
echo ""
echo "This app uses the new agent service V2 with LTV protocol."

