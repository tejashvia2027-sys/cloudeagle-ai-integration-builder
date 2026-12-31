
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, HttpUrl

from documentation.parser import parse_openapi_spec
from ai_engine.context_builder import build_api_context
from ai_engine.gemini_client import analyze_api_context
from ai_engine.code_generator import generate_integration_code


app = FastAPI(
    title="CloudEagle AI Integration Builder",
    version="1.0.0"
)


class AnalyzeRequest(BaseModel):
    documentation_url: HttpUrl


class GenerateRequest(BaseModel):
    blueprint: dict
    code_generation_context: dict


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.post("/analyze")
def analyze_documentation(request: AnalyzeRequest):
    try:
        documentation = parse_openapi_spec(
            str(request.documentation_url)
        )

        raw_spec = documentation["documentation_text"]
        api_context = build_api_context(raw_spec)
        analysis = analyze_api_context(api_context)

        return {
            "status": "success",
            "api_context": api_context,
            "analysis": analysis
        }

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="API analysis failed. Check the specification URL and AI service configuration."
        )


@app.post("/generate")
def generate_code(request: GenerateRequest):
    try:
        generated_code = generate_integration_code(
            request.blueprint,
            request.code_generation_context
        )

        return {
            "status": "success",
            "language": "python",
            "generated_code": generated_code
        }

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Code generation failed. Check the AI service configuration and input."
        )
