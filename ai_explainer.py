import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

load_dotenv()

# =====================================================
# INITIALIZE GPT MODEL
# =====================================================

llm = ChatOpenAI(
    model="gpt-5.5",
    temperature=0.3
)

# =====================================================
# GENERATE AI OVERVIEW
# =====================================================

def generate_ai_response(prompt):

    overview_prompt = f"""
    You are an AI Travel Overview Generator.

    Your task is to provide a simple and easy-to-understand summary of the itinerary.

    Requirements:

    - Use short bullet points.
    - Maximum 8 bullet points.
    - Maximum 1 sentence per bullet.
    - Use plain everyday English.
    - Write for tourists and members of the public.
    - Focus on what the traveller should know.
    - Explain the overall flow of the trip.
    - Highlight important timing considerations.
    - Mention useful route decisions when relevant.
    - Mention removed locations only when relevant.

    Use simple words.

    Examples:

    Use:
    - easy to reach
    - close together
    - possible to walk
    - less travel time
    - evening visit
    - lunch stop
    - dinner stop
    - suitable visiting time

    Avoid:
    - optimization
    - route efficiency
    - travel legs
    - walkable
    - feasibility
    - constraints
    - transport mode
    - graph
    - network
    - algorithm

    Do not explain technical details.

    Do not explain how the system works.

    Do not write long paragraphs.

    Output format:

    • ...
    • ...
    • ...
    • ...

    Itinerary Information:

    {prompt}
    """

    response = llm.invoke(
        overview_prompt
    )

    return response.content