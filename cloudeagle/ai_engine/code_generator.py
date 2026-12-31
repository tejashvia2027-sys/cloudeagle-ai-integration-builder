
import ast
from google import genai
from google.genai import types
from google.colab import userdata

from ai_engine.gemini_client import MODEL_NAME


def generate_integration_code(blueprint, api_context):

    api_key = userdata.get("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("GEMINI_API_KEY not found in Colab Secrets.")

    client = genai.Client(api_key=api_key)

    prompt = f"""
You are a Python API integration code generator.

Generate a simple, reusable Python API client using the
API documentation context and validated integration blueprint below.

INTEGRATION BLUEPRINT:
{blueprint}

API DOCUMENTATION CONTEXT:
{api_context}

REQUIREMENTS:

1. Generate Python code using the httpx library.
2. Create one client class named CalendlyIntegrationClient.
3. Use the documented API base URL.
4. Support Bearer Token authentication through a constructor argument.
5. Do not hardcode or invent credentials.
6. Implement methods for the documented endpoints in the blueprint.
7. Include documented query parameters where applicable.
8. Implement basic HTTP error handling.
9. Use a configurable request timeout.
10. Do not invent undocumented endpoints, parameters or response fields.
11. Do not include OAuth implementation.
12. Do not include database, filesystem, subprocess or shell operations.
13. Do not include code that executes itself.
14. Include docstrings and reasonable type hints.
15. Return only complete Python source code.

Do not provide explanations, Markdown fences or text outside the code.
"""

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0.1
        )
    )

    generated_code = response.text.strip()

    # Remove Markdown code fences if Gemini includes them.
    if generated_code.startswith("```"):
        lines = generated_code.splitlines()

        if lines and lines[0].startswith("```"):
            lines = lines[1:]

        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]

        generated_code = "\n".join(lines).strip()

    if not generated_code:
        raise ValueError("Gemini returned empty integration code.")

    # Basic syntax validation. This does not execute the code.
    ast.parse(generated_code)

    return generated_code
