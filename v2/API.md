# API contract

Run the API from the `v2` directory:

```bash
python3 -m uvicorn dashboard.app:app --reload
```

Interactive OpenAPI documentation is available at `/docs`; the OpenAPI JSON is at `/openapi.json`.

## Request IDs and logs

Every application response includes an `X-Request-ID` header and the same value in its JSON body. Clients may supply an 8–128 character ID containing letters, numbers, `_`, or `-`; otherwise the API generates one.

The API writes structured JSON logs for application startup/shutdown, request start/completion, validation failures, and unexpected failures. Request bodies and secrets are never logged.

## Response envelope

All JSON application endpoints use this envelope:

```json
{
  "success": true,
  "response": "Assistant response or endpoint data",
  "error": null,
  "error_code": null,
  "details": null,
  "request_id": "b9c4e1c2a8ea4b09ac7d76025b3ac2b0"
}
```

On errors, `response` is `null`. `error` remains a string for frontend compatibility; `error_code` is stable for programmatic handling, and `details` is present for validation failures.

## `POST /chat`

Send a message to the configured backend chat service.

```json
{
  "message": "Help me plan a Blender scene"
}
```

`message` is required, trimmed, cannot contain extra fields, and must be 1–4,000 characters after trimming.

Successful response (`200`):

```json
{
  "success": true,
  "response": "...",
  "error": null,
  "error_code": null,
  "details": null,
  "request_id": "..."
}
```

Validation response (`422`):

```json
{
  "success": false,
  "response": null,
  "error": "The request body is invalid.",
  "error_code": "validation_error",
  "details": [
    {
      "field": "message",
      "code": "string_too_short",
      "message": "String should have at least 1 character"
    }
  ],
  "request_id": "..."
}
```

If the configured chat service cannot respond, the endpoint returns `503` with `error_code` `chat_unavailable`. Unexpected server faults return `500` with `error_code` `internal_error` and never expose internal exception text.

## `GET /health`

Returns `200` with the same envelope; `response` contains:

```json
{
  "status": "online",
  "service": "AI Creative Platform",
  "version": "3.0"
}
```

## Blender tool actions

Jarvis can respond to commands such as:

- `Create a cube`
- `Create a scene`
- `Tell me the scene information`
- `Add lighting`
- `Move camera`

These are routed through the tool registry and Blender controller before a response is returned.

## Other HTTP errors

Unknown paths return `404`, and unsupported methods return `405`, using the same error envelope and request ID.
