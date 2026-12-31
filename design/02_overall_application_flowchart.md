# Overall Application Flowchart

```mermaid
flowchart TD
A([Start]) --> B[Open Gradio Application]
B --> C[Enter Documentation URL]
C --> D{HTTPS and Public Host Valid?}
D -- No --> E[Reject URL: SSRF Protection]
E --> Z([End])
D -- Yes --> F[Fetch OpenAPI Documentation]
F --> H{Valid OpenAPI Specification?}
H -- No --> I[Reject Invalid Documentation]
I --> Z
H -- Yes --> J[Parse API Endpoints and Schemas]
J --> K[Build API Context]
K --> L[Gemini AI Analysis]
L --> M{Valid AI Blueprint?}
M -- No --> N[Reject Malformed Output]
N --> Z
M -- Yes --> O[Generate Python Client]
O --> P[Validate Generated Code]
P --> Q{Validation Passed?}
Q -- No --> R[Display Validation Errors]
R --> Z
Q -- Yes --> S[(Save Code and Validation in SQLite)]
S --> T[Display Generated Code]
T --> U{Execute Operation?}
U -- No --> Z
U -- Yes --> V[Current Prototype: Mock Execution]
V --> W[(Save Execution History)]
W --> X[Display Simulated Response]
X --> Z
T -.-> Y[Future: User Approval and Isolated Sandbox]
Y -.-> AA[Future: Controlled Live API Execution]
```
