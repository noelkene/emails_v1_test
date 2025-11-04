"""Streamlit app that calls the agent service deployed on Cloud Run."""
import streamlit as st
import httpx
import json
import os
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Get agent service URL from environment or use default
AGENT_SERVICE_URL = os.getenv(
    "AGENT_SERVICE_URL", 
    "https://beo3-agent-service-h6cosg3a7a-uc.a.run.app"
)

async def run_agent_via_cloudrun(input_data):
    """Calls the agent service deployed on Cloud Run."""
    try:
        logger.info(f"Calling agent service at {AGENT_SERVICE_URL}")
        
        async with httpx.AsyncClient(timeout=300.0) as client:
            response = await client.post(
                f"{AGENT_SERVICE_URL}/generate-preview",
                json=input_data,
            )
            response.raise_for_status()
            result = response.json()
            
            if result.get("status") == "success":
                return result.get("preview"), None
            else:
                error_msg = result.get("error", "Unknown error")
                return None, Exception(error_msg)
                
    except httpx.HTTPStatusError as e:
        error_msg = f"HTTP error: {e.response.status_code} - {e.response.text}"
        logger.error(error_msg)
        return None, Exception(error_msg)
    except Exception as e:
        logger.error(f"Error calling agent service: {e}", exc_info=True)
        return None, e

def main():
    st.title("Generate Preview")

    customer_name = st.text_input("Customer Name", "John Doe")
    customer_email = st.text_input("Customer Email", "john.doe@example.com")
    zip_code = st.text_input("Zip Code", "94105")
    city = st.text_input("City", "San Francisco")
    state = st.text_input("State", "CA")
    age = st.number_input("Age", min_value=1, value=30)
    gender = st.selectbox("Gender", ["male", "female", "other"])
    product_info = st.text_area(
        "Description of the purchased product", 
        "This organic sunscreen offers superior sun protection without a sticky or greasy feel. With its lightweight, moisturizing cream texture, it keeps your skin hydrated and nourished. Formulated with 30% rice extract and grain fermented extracts, it's rich in vitamins B, C, E, amino acids, and minerals.\n\nThis sunscreen provides a natural, radiant glow without leaving a white cast, and it's perfect for those who want a moisturizing sunscreen that won't affect their makeup.\n\nKey Benefits:\n\nMoisturizing Cream Formula: Absorbs easily without pilling or white cast.\nStrong UV Protection: Shields skin from prolonged sun exposure with minimal ingredients.\nGrain Complex: Nourishes and strengthens skin's natural resilience.\nChoose Beauty of Joseon Relief Sun: Rice + Probiotics SPF50+/PA++++ for a moisturizing daily sunscreen that provides exceptional protection and nourishment, leaving your skin healthy and radiant"
    )
    prompt_customizations = st.text_area("Prompt Customizations", "")

    if st.button("Generate Preview"):
        input_data = {
            "customer_name": customer_name,
            "customer_email": customer_email,
            "zip_code": zip_code,
            "city": city,
            "state": state,
            "age": age,
            "gender": gender,
            "product_info": product_info,
            "prompt_customizations": prompt_customizations,
        }

        with st.spinner("Generating preview..."):
            import asyncio
            
            try:
                loop = asyncio.get_running_loop()
            except RuntimeError:
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)

            preview, error = loop.run_until_complete(run_agent_via_cloudrun(input_data))

            if error:
                st.error(f"An error occurred: {error}")
            elif preview:
                st.subheader("Generated Email")
                st.write(f"**Subject:** {preview.get('email_subject')}")
                st.write(f"**Body:**\n{preview.get('email_body')}")


if __name__ == "__main__":
    main()

