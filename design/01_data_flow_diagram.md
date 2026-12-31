# Data Flow Diagram

```mermaid
flowchart TD
U([User]) --> UI[Gradio Frontend]
UI --> P[Documentation Parser]
P <--> DOC[(Calendly OpenAPI Documentation)]
P --> C[API Context Builder]
C --> AI[Gemini AI Analysis]
AI <--> G([Gemini API])
AI --> GEN[Code Generator]
GEN <--> G
GEN --> V[Code Validator]
V --> DB[(SQLite Database)]
V --> UI
UI --> M[Mock Execution Engine]
M --> DB
DB --> UI
UI --> O([Blueprint, Python Code, Validation and Execution History])
```
