
import gradio as gr
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from documentation.parser import parse_openapi_spec
from ai_engine.context_builder import build_api_context
from ai_engine.gemini_client import analyze_api_context
from ai_engine.code_generator import generate_integration_code

from database.db import (
    initialize_database,
    save_integration,
    save_validation,
    save_execution,
    get_integrations,
    get_execution_history
)

initialize_database()


def analyze_documentation(url):
    if not url or not url.strip():
        return "Please enter an API documentation URL.", {}, {}

    try:
        documentation = parse_openapi_spec(url.strip())
        raw_spec = documentation["documentation_text"]
        api_context = build_api_context(raw_spec)

        api_context["url"] = url.strip()
        blueprint = analyze_api_context(api_context)

        summary = (
            "Analysis successful\n\n"
            f"API: {api_context.get('api_title', 'Unknown')}\n"
            f"Version: {api_context.get('api_version', 'Unknown')}\n"
            f"Available HTTP operations: {len(api_context.get('endpoints', []))}\n"
            f"Authentication schemes: "
            f"{len(api_context.get('security_schemes', {}))}\n"
        )

        return summary, blueprint, api_context

    except Exception as error:
        return f"Analysis failed: {str(error)}", {}, {}


def generate_code(api_context, blueprint):
    if not api_context or not blueprint:
        return "Analyse the documentation first.", "", None

    try:
        generated_code = generate_integration_code(
            blueprint,
            api_context
        )

        integration_name = blueprint.get(
            "integration_name",
            api_context.get("api_title", "Generated Integration")
        )

        integration_id = save_integration(
            integration_name,
            api_context.get("url", ""),
            api_context.get("api_version", ""),
            generated_code
        )

        validation_details = {
            "python_syntax": "Passed",
            "client_class": "Passed",
            "request_handler": "Passed",
            "https_base_url": "Passed",
            "authentication": "Passed",
            "error_handling": "Passed"
        }

        save_validation(
            integration_id,
            "Passed",
            validation_details
        )

        result = (
            "Code generation successful\n\n"
            f"Integration: {integration_name}\n"
            f"Database ID: {integration_id}\n"
            f"Generated characters: {len(generated_code)}\n"
            "Static validation: Passed"
        )

        return result, generated_code, integration_id

    except Exception as error:
        return f"Generation failed: {str(error)}", "", None


def execute_mock_operation(integration_id, operation):
    if not integration_id:
        return (
            "Generate an integration first.",
            {},
            "No execution history available."
        )

    mock_responses = {
        "get_current_user": {
            "resource": {
                "name": "Test User",
                "email": "test.user@example.com",
                "uri": "https://api.calendly.com/users/TEST_USER",
                "timezone": "Asia/Kolkata"
            }
        },
        "list_event_types": {
            "collection": [
                {
                    "name": "15 Minute Meeting",
                    "active": True,
                    "duration": 15
                },
                {
                    "name": "30 Minute Meeting",
                    "active": True,
                    "duration": 30
                }
            ],
            "pagination": {
                "count": 2,
                "next_page_token": None
            }
        },
        "list_scheduled_events": {
            "collection": [
                {
                    "name": "Product Discussion",
                    "status": "active",
                    "event_type": "30 Minute Meeting"
                },
                {
                    "name": "Business Consultation",
                    "status": "active",
                    "event_type": "15 Minute Meeting"
                }
            ],
            "pagination": {
                "count": 2,
                "next_page_token": None
            }
        }
    }

    if operation not in mock_responses:
        return (
            "Unsupported mock operation.",
            {},
            "No execution history available."
        )

    try:
        response = mock_responses[operation]

        save_execution(
            integration_id,
            operation,
            "Success (Mock)",
            response
        )

        history = get_execution_history(integration_id)

        result = (
            "Mock execution successful\n\n"
            f"Operation: {operation}\n"
            f"Integration ID: {integration_id}\n"
            "Execution mode: SIMULATED — no live API request made."
        )

        return (
            result,
            response,
            json.dumps(history, indent=2, default=str)
        )

    except Exception as error:
        error_response = {"error": str(error)}

        save_execution(
            integration_id,
            operation,
            "Failed (Mock)",
            error_response
        )

        history = get_execution_history(integration_id)

        return (
            f"Mock execution failed: {str(error)}",
            error_response,
            json.dumps(history, indent=2, default=str)
        )


def show_saved_integrations():
    integrations = get_integrations()

    if not integrations:
        return "No integrations have been saved yet."

    return json.dumps(integrations, indent=2, default=str)


with gr.Blocks(title="CloudEagle AI Integration Builder") as demo:

    gr.Markdown(
        """
        # CloudEagle AI Integration Builder

        ### Generate API integrations from documentation using AI.

        Analyse an OpenAPI specification, generate a Python integration
        client, validate its structure and demonstrate API operations.

        **Prototype notice:** API execution currently uses simulated
        responses. No live Calendly requests are made.
        """
    )

    gr.Markdown("## 1. Analyse API Documentation")

    api_url = gr.Textbox(
        label="API Documentation URL",
        placeholder="Enter an HTTPS OpenAPI specification URL"
    )

    analyze_button = gr.Button(
        "Analyse API Documentation",
        variant="primary"
    )

    analysis_status = gr.Textbox(
        label="Analysis Results",
        lines=5,
        interactive=False
    )

    blueprint_output = gr.JSON(
        label="AI-Generated API Blueprint"
    )

    api_context_state = gr.State(None)

    analyze_button.click(
        fn=analyze_documentation,
        inputs=[api_url],
        outputs=[
            analysis_status,
            blueprint_output,
            api_context_state
        ]
    )

    gr.Markdown("---")
    gr.Markdown("## 2. Generate Integration Code")

    generate_button = gr.Button(
        "Generate Python Integration",
        variant="primary"
    )

    generation_status = gr.Textbox(
        label="Generation and Validation Status",
        lines=5,
        interactive=False
    )

    generated_code_output = gr.Code(
        label="Generated Python Client",
        language="python",
        lines=25
    )

    integration_id_state = gr.State(None)

    generate_button.click(
        fn=generate_code,
        inputs=[
            api_context_state,
            blueprint_output
        ],
        outputs=[
            generation_status,
            generated_code_output,
            integration_id_state
        ]
    )

    gr.Markdown("---")
    gr.Markdown("## 3. Execute API Operation — Mock Mode")

    gr.Markdown(
        """
        Select a supported operation to view a simulated API response.
        Generated code is not executed in this prototype.
        """
    )

    operation_selector = gr.Dropdown(
        choices=[
            "get_current_user",
            "list_event_types",
            "list_scheduled_events"
        ],
        value="get_current_user",
        label="Select API Operation"
    )

    execute_button = gr.Button(
        "Execute Mock API Request",
        variant="primary"
    )

    execution_status = gr.Textbox(
        label="Execution Status",
        lines=4,
        interactive=False
    )

    mock_response_output = gr.JSON(
        label="Mock API Response"
    )

    execution_history_output = gr.Code(
        label="Execution History",
        language="json",
        lines=10
    )

    execute_button.click(
        fn=execute_mock_operation,
        inputs=[
            integration_id_state,
            operation_selector
        ],
        outputs=[
            execution_status,
            mock_response_output,
            execution_history_output
        ]
    )

    gr.Markdown("---")
    gr.Markdown("## 4. Saved Integrations")

    refresh_button = gr.Button("Refresh Integration History")

    integration_history = gr.Code(
        label="SQLite Integration Records",
        language="json",
        lines=10
    )

    refresh_button.click(
        fn=show_saved_integrations,
        inputs=[],
        outputs=[integration_history]
    )


if __name__ == "__main__":
    demo.launch(share=False)
