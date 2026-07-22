import json
import logging
import re
import time
from contextlib import asynccontextmanager
from datetime import UTC, datetime
from typing import Any
from uuid import uuid4

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, ConfigDict, Field
from starlette.exceptions import HTTPException as StarletteHTTPException

from ai.agent import Agent, AgentUnavailableError
from ai.modes import normalize_mode
from blender.controller import BlenderController


APP_NAME = "AI Creative Platform"
APP_VERSION = "3.0"
REQUEST_ID_HEADER = "X-Request-ID"
REQUEST_ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]{8,128}$")


class JsonFormatter(logging.Formatter):
    """Formats API logs as one JSON object per line."""

    context_fields = (
        "request_id",
        "method",
        "path",
        "status_code",
        "duration_ms",
        "error_code",
    )

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "timestamp": datetime.now(UTC).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "event": record.getMessage(),
        }

        for field in self.context_fields:
            value = getattr(record, field, None)
            if value is not None:
                payload[field] = value

        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)

        return json.dumps(payload, default=str)


def configure_logging() -> logging.Logger:
    logger = logging.getLogger("ai_creative.api")
    logger.setLevel(logging.INFO)
    logger.propagate = False

    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(JsonFormatter())
        logger.addHandler(handler)

    return logger


logger = configure_logging()


class ChatRequest(BaseModel):
    """Validated body accepted by the chat endpoint."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    message: str = Field(
        min_length=1,
        max_length=4_000,
        description="The user message to send to the assistant.",
    )
    mode: str = Field(default="CREATOR", max_length=20)


class ValidationDetail(BaseModel):
    field: str
    code: str
    message: str


class HealthStatus(BaseModel):
    status: str
    service: str
    version: str


class ApiResponse(BaseModel):
    """Envelope returned by the JSON API endpoints."""

    success: bool
    response: str | HealthStatus | None = None
    error: str | None = None
    error_code: str | None = None
    details: list[ValidationDetail] | None = None
    request_id: str


def get_request_id(request: Request) -> str:
    return getattr(request.state, "request_id", uuid4().hex)


def success_response(request: Request, response: str | HealthStatus) -> ApiResponse:
    return ApiResponse(
        success=True,
        response=response,
        error=None,
        error_code=None,
        details=None,
        request_id=get_request_id(request),
    )


def error_response(
    request: Request,
    *,
    status_code: int,
    error_code: str,
    message: str,
    details: list[ValidationDetail] | None = None,
    headers: dict[str, str] | None = None,
) -> JSONResponse:
    payload = ApiResponse(
        success=False,
        response=None,
        error=message,
        error_code=error_code,
        details=details,
        request_id=get_request_id(request),
    )

    return JSONResponse(
        status_code=status_code,
        content=payload.model_dump(mode="json"),
        headers=headers,
    )


def validation_details(errors: list[dict[str, Any]]) -> list[ValidationDetail]:
    details = []

    for error in errors:
        location = [str(part) for part in error["loc"] if part != "body"]
        details.append(
            ValidationDetail(
                field=".".join(location) or "body",
                code=error["type"],
                message=error["msg"],
            )
        )

    return details


def request_log_context(request: Request) -> dict[str, str]:
    return {
        "request_id": get_request_id(request),
        "method": request.method,
        "path": request.url.path,
    }


@asynccontextmanager
async def lifespan(_: FastAPI):
    logger.info(
        "application_started",
        extra={"service": APP_NAME, "version": APP_VERSION},
    )
    yield
    logger.info(
        "application_stopped",
        extra={"service": APP_NAME, "version": APP_VERSION},
    )


app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
    description=(
        "API for the AI Creative Platform. JSON API endpoints return the "
        "documented ApiResponse envelope."
    ),
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"^https?://(localhost|127\.0\.0\.1)(:\d+)?$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=[REQUEST_ID_HEADER],
)

templates = Jinja2Templates(directory="dashboard/templates")

app.mount(
    "/static",
    StaticFiles(directory="dashboard/static"),
    name="static",
)

agent = Agent()
blender = BlenderController()


@app.middleware("http")
async def add_request_context(request: Request, call_next):
    supplied_request_id = request.headers.get(REQUEST_ID_HEADER, "")
    request.state.request_id = (
        supplied_request_id
        if REQUEST_ID_PATTERN.fullmatch(supplied_request_id)
        else uuid4().hex
    )
    started_at = time.perf_counter()
    context = request_log_context(request)
    logger.info("request_started", extra=context)

    try:
        response = await call_next(request)
    except Exception:
        logger.exception("request_failed", extra=context)
        raise

    duration_ms = round((time.perf_counter() - started_at) * 1_000, 2)
    response.headers[REQUEST_ID_HEADER] = request.state.request_id
    logger.info(
        "request_completed",
        extra={
            **context,
            "status_code": response.status_code,
            "duration_ms": duration_ms,
        },
    )
    return response


@app.exception_handler(RequestValidationError)
async def handle_validation_error(request: Request, exc: RequestValidationError):
    details = validation_details(exc.errors())
    logger.info(
        "request_validation_failed",
        extra={**request_log_context(request), "error_code": "validation_error"},
    )
    return error_response(
        request,
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        error_code="validation_error",
        message="The request body is invalid.",
        details=details,
    )


@app.exception_handler(StarletteHTTPException)
async def handle_http_error(request: Request, exc: StarletteHTTPException):
    error_codes = {
        status.HTTP_404_NOT_FOUND: ("not_found", "The requested resource was not found."),
        status.HTTP_405_METHOD_NOT_ALLOWED: (
            "method_not_allowed",
            "This HTTP method is not allowed for the requested resource.",
        ),
    }
    error_code, message = error_codes.get(
        exc.status_code,
        ("http_error", "The request could not be completed."),
    )
    logger.info(
        "http_error",
        extra={
            **request_log_context(request),
            "status_code": exc.status_code,
            "error_code": error_code,
        },
    )
    return error_response(
        request,
        status_code=exc.status_code,
        error_code=error_code,
        message=message,
        headers=exc.headers,
    )


@app.exception_handler(Exception)
async def handle_unexpected_error(request: Request, exc: Exception):
    logger.exception("unexpected_error", extra=request_log_context(request))
    return error_response(
        request,
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        error_code="internal_error",
        message="An unexpected server error occurred.",
    )


@app.get("/", include_in_schema=False)
async def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"title": APP_NAME},
    )


@app.post(
    "/chat",
    response_model=ApiResponse,
    status_code=status.HTTP_200_OK,
    responses={
        status.HTTP_422_UNPROCESSABLE_CONTENT: {"model": ApiResponse},
        status.HTTP_503_SERVICE_UNAVAILABLE: {"model": ApiResponse},
        status.HTTP_500_INTERNAL_SERVER_ERROR: {"model": ApiResponse},
    },
    tags=["chat"],
    summary="Send a chat message",
)
async def chat(message: ChatRequest, request: Request):
    try:
        response = agent.process(message.message, mode=normalize_mode(message.mode))
    except AgentUnavailableError:
        logger.exception("chat_service_unavailable", extra=request_log_context(request))
        response = "The chat service is temporarily unavailable."

    return success_response(request, response)


@app.get(
    "/health",
    response_model=ApiResponse,
    tags=["system"],
    summary="Get API health",
)
async def health(request: Request):
    return success_response(
        request,
        HealthStatus(
            status="online",
            service=APP_NAME,
            version=APP_VERSION,
        ),
    )


@app.get("/status", tags=["system"], summary="Get live assistant status")
async def live_status():
    blender_result = blender.execute("scene_info")
    return {
        "status": "ready",
        "mode": agent.mode,
        "blender": "connected" if blender_result.get("status") == "ok" else "offline",
        "memory": {
            "loaded": not agent.memory.load_error,
            "messages": len(agent.memory.messages),
            "projects": len(agent.memory.projects),
        },
        "project": agent.memory.last_project(),
        "scene_plan": agent.memory.preferences.get("last_scene_plan"),
        "execution": agent.memory.preferences.get("last_execution", []),
        "voice": {"status": "web microphone available through browser controls", "wake_phrase": "jarvis"},
        "diagnostics": {"warnings": [], "tools": agent.tools.list_available_tools()},
    }
