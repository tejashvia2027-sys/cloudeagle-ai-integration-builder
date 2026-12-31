
import ast
import re
from google import genai
from google.genai import types
from google.colab import userdata
from ai_engine.gemini_client import MODEL_NAME


def validate_generated_code(code):
    if not code:
        raise ValueError("Gemini returned empty code.")

    tree = ast.parse(code)

    client_class = next(
        (node for node in tree.body
         if isinstance(node, ast.ClassDef)
         and node.name == "CalendlyIntegrationClient"),
        None
    )

    if client_class is None:
        raise ValueError("CalendlyIntegrationClient class missing.")

    methods = {
        node.name for node in client_class.body
        if isinstance(node, ast.FunctionDef)
    }

    if "_request" not in methods:
        raise ValueError("Request handler missing.")

    base_url = None

    # Check module-level and class-level BASE_URL declarations.
    for scope in [tree] + [client_class]:
        for node in scope.body:
            if isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Name) and target.id == "BASE_URL":
                        base_url = ast.literal_eval(node.value)

    if not isinstance(base_url, str):
        raise ValueError("BASE_URL must be a string.")

    if not base_url.startswith("https://"):
        raise ValueError("BASE_URL must use HTTPS.")

    if any(char in base_url for char in "[]()"):
        raise ValueError("BASE_URL contains Markdown formatting.")

    required = [
        "import httpx",
        "import logging",
        "Authorization",
        "httpx.HTTPStatusError",
        "httpx.RequestError",
        "timeout"
    ]

    missing = [item for item in required if item not in code]

    if missing:
        raise ValueError("Generated code missing: " + ", ".join(missing))

    return True


def generate_integration_code(blueprint, api_context):
    api_key = userdata.get("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("GEMINI_API_KEY not found in Colab Secrets.")

    client = genai.Client(api_key=api_key)

    prompt = f"""
Generate a complete reusable Python REST API client.

BLUEPRINT:
{blueprint}

API DOCUMENTATION:
{api_context}

MANDATORY REQUIREMENTS:

1. Use httpx.
2. Create CalendlyIntegrationClient.
3. Define BASE_URL as a module-level Python string.
4. Its exact value must be https://api.calendly.com
5. Write the URL as plain text inside quotation marks.
6. Never use Markdown hyperlink syntax.
7. Never put square brackets or parentheses around the URL.
8. Implement Bearer Token authentication through constructor.
9. Never hardcode or log credentials.
10. Implement documented blueprint endpoints and parameters.
11. Support documented pagination parameters.
12. Configure request timeout.
13. Handle httpx.HTTPStatusError.
14. Handle httpx.RequestError.
15. Import and configure Python logging.
16. Log outgoing requests and successful responses.
17. Log HTTP and network failures.
18. Do not expose tokens in logs or errors.
19. Return None for HTTP 204.
20. Include docstrings and type hints.
21. Do not invent undocumented API details.
22. Do not implement OAuth flows.
23. Do not include database, filesystem, subprocess or shell operations.
24. Do not execute generated code.

Return only complete Python source code without Markdown fences.
"""

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
        config=types.GenerateContentConfig(temperature=0.1)
    )

    generated_code = (response.text or "").strip()

    if generated_code.startswith("```"):
        lines = generated_code.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        generated_code = "\n".join(lines).strip()

    # Normalize Markdown URLs.
    generated_code = re.sub(
        r'\[([^\]]+)\]\((https?://[^)]+)\)',
        lambda match: match.group(2),
        generated_code
    )

    validate_generated_code(generated_code)

    return generated_code
