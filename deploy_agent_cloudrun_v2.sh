#!/bin/bash
# Script to deploy agent service v2 to Cloud Run (new version with LTV protocol)

set -e

PROJECT_ID="platinum-banner-303105"
LOCATION="us-central1"
SERVICE_NAME="beo3-agent-service-v2"

echo "🚀 Deploying Agent Service V2 (LTV Protocol) to Cloud Run..."
echo ""

IMAGE_NAME="gcr.io/${PROJECT_ID}/${SERVICE_NAME}"

# Build the Docker image (temporarily rename Dockerfile)
echo "📦 Building Docker image..."
cp Dockerfile.agent Dockerfile.agent.tmp
mv Dockerfile Dockerfile.streamlit 2>/dev/null || true
mv Dockerfile.agent Dockerfile
gcloud builds submit --tag ${IMAGE_NAME} --project=${PROJECT_ID}
mv Dockerfile Dockerfile.agent
mv Dockerfile.streamlit Dockerfile 2>/dev/null || true

# Deploy to Cloud Run
echo "☁️ Deploying to Cloud Run..."
gcloud run deploy ${SERVICE_NAME} \
    --image ${IMAGE_NAME} \
    --platform managed \
    --region ${LOCATION} \
    --project ${PROJECT_ID} \
    --allow-unauthenticated \
    --memory 4Gi \
    --cpu 2 \
    --timeout 300 \
    --set-env-vars="GOOGLE_CLOUD_PROJECT=${PROJECT_ID},LOCATION=${LOCATION}"

echo ""
echo "✅ Deployment complete!"
echo ""
echo "🔗 Your agent service V2 is available at:"
AGENT_URL=$(gcloud run services describe ${SERVICE_NAME} --region=${LOCATION} --project=${PROJECT_ID} --format='value(status.url)')
echo ${AGENT_URL}
echo ""
echo "Update your Streamlit app to use: ${AGENT_URL}/generate-preview"

