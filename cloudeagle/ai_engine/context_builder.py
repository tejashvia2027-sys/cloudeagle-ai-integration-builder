
def resolve_schema(schema, schemas, depth=0, visited=None):
    """
    Resolve local OpenAPI schema references recursively.
    Protects against circular references and excessive recursion.
    """

    if visited is None:
        visited = set()

    if depth > 10:
        return {"_note": "Maximum schema resolution depth reached"}

    if not isinstance(schema, dict):
        return schema

    if "$ref" in schema:
        reference = schema["$ref"]

        if not reference.startswith("#/components/schemas/"):
            return {"_unresolved_reference": reference}

        name = reference.split("/")[-1]

        if name in visited:
            return {"_circular_reference": name}

        if name not in schemas:
            return {"_unresolved_reference": reference}

        new_visited = visited | {name}

        resolved = resolve_schema(
            schemas[name],
            schemas,
            depth + 1,
            new_visited
        )

        return resolved

    result = {}

    for key, value in schema.items():

        if isinstance(value, dict):
            result[key] = resolve_schema(
                value,
                schemas,
                depth + 1,
                visited.copy()
            )

        elif isinstance(value, list):
            result[key] = [
                resolve_schema(
                    item,
                    schemas,
                    depth + 1,
                    visited.copy()
                ) if isinstance(item, dict) else item
                for item in value
            ]

        else:
            result[key] = value

    return result


def build_api_context(openapi_data, selected_endpoints=None):
    """
    Extract selected API operations from an OpenAPI specification.

    selected_endpoints:
        Optional list of endpoint paths.
        If omitted, all documented paths are considered.
    """

    if not isinstance(openapi_data, dict):
        raise ValueError("OpenAPI document must be a dictionary.")

    paths = openapi_data.get("paths", {})

    if not isinstance(paths, dict):
        raise ValueError("OpenAPI paths must be a dictionary.")

    info = openapi_data.get("info", {})

    components = openapi_data.get("components", {})
    schemas = components.get("schemas", {})
    security_schemes = components.get("securitySchemes", {})

    supported_methods = {
        "get", "post", "put", "patch", "delete",
        "head", "options", "trace"
    }

    selected = (
        set(selected_endpoints)
        if selected_endpoints is not None
        else set(paths.keys())
    )

    endpoints = []

    for path, path_item in paths.items():

        if path not in selected:
            continue

        if not isinstance(path_item, dict):
            continue

        common_parameters = path_item.get("parameters", [])

        for method, operation in path_item.items():

            if method.lower() not in supported_methods:
                continue

            if not isinstance(operation, dict):
                continue

            parameters = []

            combined_parameters = (
                common_parameters
                + operation.get("parameters", [])
            )

            for parameter in combined_parameters:

                if not isinstance(parameter, dict):
                    continue

                resolved_parameter = {
                    "name": parameter.get("name"),
                    "in": parameter.get("in"),
                    "required": parameter.get("required", False),
                    "description": parameter.get("description"),
                    "schema": resolve_schema(
                        parameter.get("schema", {}),
                        schemas
                    )
                }

                parameters.append(resolved_parameter)

            request_body = None

            if isinstance(operation.get("requestBody"), dict):

                body = operation["requestBody"]

                request_body = {
                    "required": body.get("required", False),
                    "description": body.get("description"),
                    "content": {}
                }

                for content_type, content in body.get(
                    "content", {}
                ).items():

                    if isinstance(content, dict):
                        request_body["content"][content_type] = {
                            "schema": resolve_schema(
                                content.get("schema", {}),
                                schemas
                            )
                        }

            responses = {}

            for status_code, response in operation.get(
                "responses", {}
            ).items():

                if not isinstance(response, dict):
                    continue

                response_data = {
                    "description": response.get("description", ""),
                    "content": {}
                }

                for content_type, content in response.get(
                    "content", {}
                ).items():

                    if isinstance(content, dict):
                        response_data["content"][content_type] = {
                            "schema": resolve_schema(
                                content.get("schema", {}),
                                schemas
                            )
                        }

                responses[status_code] = response_data

            endpoints.append({
                "path": path,
                "method": method.upper(),
                "operation_id": operation.get("operationId"),
                "summary": operation.get("summary"),
                "description": operation.get("description"),
                "parameters": parameters,
                "request_body": request_body,
                "responses": responses,
                "security": operation.get(
                    "security",
                    openapi_data.get("security", [])
                ),
                "tags": operation.get("tags", [])
            })

    missing_paths = selected - set(paths.keys())

    if missing_paths:
        raise ValueError(
            f"Selected paths not found in specification: "
            f"{sorted(missing_paths)}"
        )

    return {
        "api_title": info.get("title", "Unknown API"),
        "api_version": info.get("version", "Unknown"),
        "openapi_version": openapi_data.get("openapi"),
        "base_urls": openapi_data.get("servers", []),
        "security_schemes": security_schemes,
        "endpoints": endpoints
    }
