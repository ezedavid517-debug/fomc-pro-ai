import os

def ai_commentary(asset, signal, price, date, api_key=None):
    key=api_key or os.getenv("OPENAI_API_KEY")
    if not key:
        return "Enter an OpenAI API key above or set OPENAI_API_KEY in Termux. Create a key at https://platform.openai.com/api-keys. API usage is billed separately."
    try:
        from openai import OpenAI
        client=OpenAI(api_key=key)
        model=os.getenv("OPENAI_MODEL","gpt-5.5")
        prompt=f"""Explain this market dashboard snapshot for an advanced but cautious trader. Do not invent live news, macro releases, FOMC outcomes, or probabilities. Clearly separate observed facts from interpretation. Discuss limitations and what would invalidate the setup. No guaranteed predictions or personalized investment advice.
Instrument: {asset}; latest close: {price}; date: {date}; signal: {signal}"""
        resp=client.responses.create(model=model,input=prompt,store=False)
        return resp.output_text
    except Exception as e:
        return f"OpenAI request failed: {e}. Check API key, model setting and API billing."
