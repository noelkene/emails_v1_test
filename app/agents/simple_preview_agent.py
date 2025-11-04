"""SimplePreviewAgent: Simplified version for preview email generation without Shopify parsing."""
from google.adk.agents import SequentialAgent, LlmAgent
from google.adk.tools import google_search
from app.tools.census_tools import get_median_income

# Simplified agent that skips ShopifyParserAgent since we pass data directly
simple_preview_agent = SequentialAgent(
    name="SimplePreviewAgent",
    sub_agents=[
        LlmAgent(
            name="DataEnrichmentAgent",
            model="gemini-2.5-flash",
            instruction="""
            You are a data enrichment specialist.
            The customer's ZIP code is {zip_code}.
            Your job is to use the 'get_median_income' tool to find the
            median household income for the given ZIP code.
            """,
            description="Gets the median income for a customer's ZIP code.",
            tools=[get_median_income],
            output_key="median_income",
        ),
        LlmAgent(
            name="LocalResearchAgent",
            model="gemini-2.5-flash",
            instruction="""
            You are a local research analyst.
            The customer is a {age} year old {gender} from {city}, {state}.
            Your job is to use the Google Search tool to find timely, local
            environmental news and relevant health studies for this demographic.

            Focus on recent news (last 6-12 months) and studies relevant to the demographic.
            Summarize your findings.
            """,
            description="Finds local news and health studies relevant to the customer.",
            tools=[google_search],
            output_key="local_research_news",
        ),
        LlmAgent(
            name="CopywriterAgent",
            model="gemini-2.5-pro",
            instruction="""
            You are an expert marketing copywriter.
            Your task is to write a personalized email to {customer_name}.

            Here is the information you need to use:
            - Product Information: {product_info}
            - Median Income: {median_income}
            - Local Research: {local_research_news}

            Your tone should be adjusted based on the median income:
            - High income: Sophisticated, focused on quality and long-term value.
            - Low income: Empathetic, focused on affordability and practical benefits.

            Here are some additional instructions from the user:
            {prompt_customizations}

            Synthesize the local research data into the email to make it highly relevant.
            The final output should be a JSON object with two keys: 'email_subject' and 'email_body'.
            Save this JSON object to the session state under the key 'final_email_content'.
            """,
            description="Writes the final, personalized email copy.",
            output_key="final_email_content",
        ),
    ],
)

