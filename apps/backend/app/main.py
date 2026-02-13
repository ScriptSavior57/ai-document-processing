import os

from fastapi import APIRouter, FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.openapi.utils import get_openapi

from app.api.v1.exceptions.custom_exception_handler import (
    http_exception_handler,
    validation_exception_handler,
)
from app.api.v1.middlewares.cors_middleware import setup_cors_middleware
from app.api.v1.middlewares.logging_middleware import setup_logging_middleware
from app.api.v1.routers import (
    drawing_equipment,
    drawing_floor,
    drawing_room,
    drawing_table_figure,
)
from app.core.config import get_config

app = FastAPI(
    title="Document Check API",
    version="1.0.0",
    swagger_ui_parameters={"persistAuthorization": True},
    swagger_ui_oauth2_redirect_url="/api/oauth2-redirect",
)


# Dependency injection to get config
async def get_config_dependency():
    return get_config()


# Load configuration on application startup
@app.on_event("startup")
async def startup_event():
    app.state.config = get_config()
    # Required initialization processing


# Custom OpenAPI
def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema

    openapi_schema = get_openapi(
        title=app.title,
        version=app.version,
        routes=app.routes,
    )

    # Add Bearer token authentication - simplified to use only one method
    openapi_schema["components"] = openapi_schema.get("components", {})
    openapi_schema["components"]["securitySchemes"] = {
        "bearerAuth": {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT",
            "description": "Enter your JWT token without the Bearer prefix",
        }
    }

    # Apply global security requirement
    openapi_schema["security"] = [{"bearerAuth": []}]

    app.openapi_schema = openapi_schema
    return app.openapi_schema


app.openapi = custom_openapi


# Middlewares
setup_logging_middleware(app)
setup_cors_middleware(app)

# Exception Handlers
app.add_exception_handler(HTTPException, http_exception_handler)
app.add_exception_handler(ValueError, validation_exception_handler)
app.add_exception_handler(TypeError, validation_exception_handler)

if os.getenv("PYTEST_CURRENT_TEST") is None:
    from app.api.v1.routers import (
        auth,
        batch5,
        building,
        drawing,
        equipment,
        equipment_figure,
        equipment_room,
        file,
        floor,
        floor_room,
        generation,
        job,
        notifications,
        room,
        step_functions,
        table_figure,
        user,
    )

    v1_router = APIRouter(prefix="/api/v1")
    v1_router.include_router(auth.router)
    v1_router.include_router(user.router, prefix="/users")
    v1_router.include_router(job.router, prefix="/jobs")
    v1_router.include_router(drawing.router, prefix="/drawings")
    v1_router.include_router(floor.router, prefix="/floors")
    v1_router.include_router(room.router, prefix="/rooms")
    v1_router.include_router(equipment.router, prefix="/equipments")
    v1_router.include_router(building.router, prefix="/buildings")
    v1_router.include_router(generation.router, prefix="/generations")
    v1_router.include_router(table_figure.router, prefix="/table-figures")
    v1_router.include_router(drawing.router, prefix="/drawings")
    v1_router.include_router(file.router, prefix="/files")
    v1_router.include_router(drawing_equipment.router, prefix="/drawing-equipment")
    v1_router.include_router(drawing_table_figure.router, prefix="/drawing-table-figure")
    v1_router.include_router(drawing_floor.router, prefix="/drawing-floor")
    v1_router.include_router(drawing_room.router, prefix="/drawing-room")
    v1_router.include_router(floor_room.router, prefix="/floor-room")
    v1_router.include_router(equipment_room.router, prefix="/equipment-room")
    v1_router.include_router(equipment_figure.router, prefix="/equipment-figure")
    v1_router.include_router(step_functions.router, prefix="/step-functions")
    v1_router.include_router(notifications.router, prefix="/notifications")
    v1_router.include_router(batch5.router)
    app.include_router(v1_router)
else:
    # Only import and include routers needed for current test
    if "test_login_router" in os.getenv("PYTEST_CURRENT_TEST", ""):
        from app.api.v1.routers import auth

        app.include_router(auth.router, prefix="/api/v1")


# health
@app.get("/")
async def read_root():
    return {"message": "Backend up and running"}

@app.exception_handler(RequestValidationError)
async def validation_exception_handler_wrapper(request, exc):
    return await validation_exception_handler(request, exc)


if __name__ == "__main__":
    import uvicorn  # type: ignore

    uvicorn.run(app, host="0.0.0.0", port=8000)
