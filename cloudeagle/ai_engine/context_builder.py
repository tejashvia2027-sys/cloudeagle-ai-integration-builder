
def resolve_schema(schema, schemas, depth=0, visited=None):
    """Resolve local OpenAPI schema references recursively."""

    if visited is None:
        visited = set()

    if depth > 10 or not isinstance(schema, dict):
        return schema

    if "$ref" in schema:
        ref = schema["$ref"]

        prefix = "#/components/schemas/"

        if not ref.startswith(prefix):
            return {"reference": ref}

        schema_name = ref[len(prefix):]

        if schema_name in visited:
            return {"reference": ref, "circular_reference": True}

        referenced_schema = schemas.get(schema_name)

        if not isinstance(referenced_schema, dict):
            return {"reference": ref, "unresolved": True}

        return resolve_schema(
            referenced_schema,
            schemas,
            depth + 1,
            visited | {schema_name}
        )

    resolved = {}

    for key, value in schema.items():
        if isinstance(value, dict):
            resolved[key] = resolve_schema(
                value, schemas, depth + 1, visited
            )
        elif isinstance(value, list):
            resolved[key] = [
                resolve_schema(item, schemas, depth + 1, visited)
                if isinstance(item, dict) else item
                for item in value
            ]
        else:
            resolved[key] = value

    return resolved


def build_api_context(openapi_data, selected_endpoints=None):
    """Extract relevant API information from an OpenAPI document."""

    # Accept either the parser output or a raw OpenAPI specification.
    if "documentation_text" in openapi_data:
        openapi_data = openapi_data["documentation_text"]

    if not isinstance(openapi_data, dict):
        raise ValueError("Invalid OpenAPI specification.")

    info = openapi_data.get("info", {})
    paths = openapi_data.get("paths", {})
    components = openapi_data.get("components", {})

    schemas = components.get("schemas", {})
    security_schemes = components.get("securitySchemes", {})

    api_context = {
        "api_title": info.get("title", "Unknown API"),
        "api_version": info.get("version", "Unknown"),
        "openapi_version": openapi_data.get("openapi", "Unknown"),
        "base_urls": [
            server.get("url")
            for server in openapi_data.get("servers", [])
            if server.get("url")
        ],
        "security_schemes": security_schemes,
        "endpoints": []
    }

    common_methods = {
        "get", "post", "put", "patch", "delete",
        "options", "head", "trace"
    }

    for path, path_item in paths.items():

        if not isinstance(path_item, dict):
            continue

        common_parameters = path_item.get("parameters", [])

        for method, operation in path_item.items():

            if method.lower() not in common_methods:
                continue

            if not isinstance(operation, dict):
                continue

            if selected_endpoints and path not in selected_endpoints:
                continue

            parameters = (
                common_parameters
                + operation.get("parameters", [])
            )

            endpoint = {
                "path": path,
                "method": method.upper(),
                "operation_id": operation.get("operationId"),
                "summary": operation.get("summary", ""),
                "description": operation.get("description", ""),
                "parameters": [
                    resolve_schema(parameter, schemas)
                    for parameter in parameters
                ],
                "request_body": resolve_schema(
                    operation.get("requestBody", {}),
                    schemas
                ),
                "responses": resolve_schema(
                    operation.get("responses", {}),
                    schemas
                ),
                "security": operation.get(
                    "security",
                    openapi_data.get("security", [])
                ),
                "tags": operation.get("tags", [])
            }

            api_context["endpoints"].append(endpoint)

    return api_context
