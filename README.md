# CloudEagle AI Integration Builder

**AI-powered SaaS integration code generator**

Developed by Tej as a job application assignment.

## 1. Project Overview

CloudEagle AI Integration Builder is a prototype designed to simplify SaaS integration development. It uses Google's Gemini AI to analyse OpenAPI specifications and generate Python API client code.

The prototype demonstrates this workflow using the Calendly API.

## 2. Objectives

- Automate API documentation analysis.
- Identify endpoints, authentication schemes and pagination information.
- Generate reusable Python integration code.
- Perform basic static validation.
- Store integration and execution records.
- Demonstrate API operations using mock responses.

## 3. Technology Stack

| Component | Technology |
|---|---|
| Language | Python |
| AI Model | Google Gemini |
| Frontend | Gradio |
| Backend API | FastAPI |
| Database | SQLite |
| HTTP Client | HTTPX |
| Documentation Parsing | PyYAML, JSON, BeautifulSoup |
| Code Validation | Python AST |
| Development | Google Colab |
| Version Control | Git and GitHub |
| UI Design | Figma |

## 4. System Workflow

1. User provides an HTTPS OpenAPI specification URL.
2. Documentation parser retrieves and parses the specification.
3. Context builder extracts API metadata, endpoints and authentication information.
4. Gemini analyses the API context and generates a structured blueprint.
5. Gemini generates a Python integration client.
6. Static validation checks syntax and essential code structure.
7. Integration details and generated code are saved in SQLite.
8. Mock operations demonstrate predefined API responses.
9. Execution history is stored in SQLite.

## 5. Key Features

### API Documentation Analysis
- Supports JSON and YAML OpenAPI specifications.
- Extracts API metadata, paths, HTTP methods and security schemes.
- Resolves local schema references.
- Identifies documented authentication and pagination information.

### AI Code Generation
- Gemini-powered Python client generation.
- Bearer token authentication support.
- HTTP request handling and timeouts.
- Basic HTTP and network error handling.
- Request and error logging.

### Static Validation
- Python syntax validation.
- Required client class and request handler checks.
- HTTPS base URL verification.
- Basic authentication and error-handling checks.

### Database

| Table | Purpose |
|---|---|
| integrations | Integration metadata |
| generated_code | Generated Python code |
| validation_results | Validation records |
| execution_history | Execution records |

### Mock Execution

The prototype demonstrates three predefined operations:
- `get_current_user`
- `list_event_types`
- `list_scheduled_events`

These operations return simulated JSON responses. Generated code is not executed and no live Calendly API requests are made.

## 6. Project Structure

```text
cloudeagle-ai-integration-builder/
├── README.md
└── cloudeagle/
    ├── ai_engine/
    │   ├── context_builder.py
    │   ├── gemini_client.py
    │   └── code_generator.py
    ├── backend/
    │   └── api.py
    ├── database/
    │   └── db.py
    ├── documentation/
    │   └── parser.py
    ├── frontend/
    │   └── app.py
    ├── generated_integrations/
    │   └── calendly_integration_client.py
    ├── tests/
    │   └── test_api.py
    ├── requirements.txt
    └── main.py
```

## 7. Setup and Execution

Install dependencies from the `cloudeagle` directory:

```bash
pip install -r requirements.txt
```

Configure a Gemini API key in Google Colab Secrets using the name `GEMINI_API_KEY`. Do not hardcode credentials or commit them to GitHub.

Launch the Gradio frontend from the `cloudeagle` directory:

```bash
python frontend/app.py
```

Launch the FastAPI backend separately:

```bash
uvicorn backend.api:app --reload
```

Available backend endpoints:

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Health check |
| POST | `/analyze` | Analyse API documentation |
| POST | `/generate` | Generate integration code |

FastAPI interactive documentation: `http://127.0.0.1:8000/docs`

Note: The current Gradio frontend calls application modules directly. It is not yet connected to the FastAPI endpoints. Gemini credential retrieval currently uses Google Colab Secrets and requires adaptation for standalone deployment.

## 8. Security Safeguards

- HTTPS-only documentation URL validation.
- Rejection of localhost and non-public IP destinations during URL validation.
- Redirects disabled when fetching API specifications.
- Credentials retrieved from Colab Secrets.
- Static validation of generated code.
- No automatic execution of AI-generated code.
- Mock operations use predefined responses.

Production deployment would additionally require stronger SSRF protection, secure credential storage, tenant isolation, rate limiting and isolated execution environments.

## 9. Current Limitations

- API execution uses simulated responses, not live Calendly requests.
- Generated code is not executed by the application.
- Pagination parameters are supported where documented, but automatic multi-page retrieval is not implemented.
- A complete OAuth authorization lifecycle is not implemented.
- Static validation does not guarantee functional correctness or security.
- Calendly scheduling activity is not equivalent to comprehensive SaaS licence or product-usage analytics.

## 10. Future Improvements

- Connect the Gradio frontend to FastAPI.
- Add secure authentication and credential management.
- Support additional SaaS API specifications.
- Implement automatic pagination.
- Expand generated-code testing.
- Introduce isolated sandbox execution.
- Add integration monitoring and analytics.

## 11. Product Design

The interface and prototype journey were designed in Figma:

Dashboard → Create Integration → API Analysis → Generated Code → Validation Results

## 12. Disclaimer

This project was developed as a job application assignment to demonstrate AI-assisted API documentation analysis, code generation, basic validation, backend development and prototype design.

It is a prototype, not an officially released CloudEagle product or a production integration service.


---

# Architecture and Application Demonstration

## 1. System Architecture

The CloudEagle AI Integration Builder follows a modular architecture consisting of a Gradio frontend, Python processing modules, Gemini AI integration, a FastAPI backend, and SQLite persistence.

### Data Flow Diagram
[View Data Flow Diagram](design/01_data_flow_diagram.md)

### Overall Application Flowchart
[View Overall Application Flowchart](design/02_overall_application_flowchart.md)

### Future Sandbox Architecture
[View Proposed Sandbox Architecture](design/03_future_sandbox_architecture.md)

> Note: The sandbox is a proposed future-production safeguard. The current prototype uses mock execution and does not execute AI-generated code.

## 2. Application Screenshots

### Dashboard
![CloudEagle Application Dashboard](screenshots/Dashboard.png)

### API Documentation Analysis
![API Analysis](screenshots/API_Analysis.png)

### AI-Generated Python Integration Code
![Generated Integration Code](screenshots/Generated_Code.png)

### Mock Execution and Results
![Mock Execution](screenshots/Mock_Execution.png)

## 3. Execution and Security

- API documentation is retrieved and parsed from an OpenAPI specification.
- Gemini AI analyses the API context and generates an integration blueprint.
- Python integration code is generated and subjected to structural and syntax validation.
- Generated code is not executed by the current prototype.
- Mock operations demonstrate the execution workflow using predefined responses.
- Integration records, generated code, validation results and mock execution history are stored in SQLite.
- API credentials are maintained separately using Colab Secrets and are not included in the repository.

## 4. Prototype Limitations

This is a functional proof of concept, not a production deployment.

- Live Calendly API execution is not implemented.
- Mock execution uses predefined responses.
- Full OAuth lifecycle management is not implemented.
- Automatic multi-page pagination traversal is not implemented.
- Isolated sandbox execution is proposed for a future production version.
