# Backend Architecture

## Architecture Overview

This project is designed based on Clean Architecture. It consists of the following three main layers:

1. Domain Layer
   - Core of business logic
   - Depended upon by other layers (higher-level concept)
   - Implemented in Pure Python with no external dependencies

2. Application Layer
   - Implementation of use cases
   - Operations on domain objects
   - Conversion between DTOs and domain objects

3. Infrastructure Layer
   - Integration with external systems
   - Database access
   - Storage operations

## Dependency Direction

Following the Dependency Inversion Principle (DIP), the dependency relationships are as follows:

```
Infrastructure Layer → Domain Layer ← Application Layer
```

Example:
- Domain layer defines interfaces for "what functionality is needed"
- Infrastructure layer implements those interfaces concretely
- This ensures the domain layer (business logic) does not depend on concrete implementations in the infrastructure layer

## Directory Structure

```
app/
├── domain/                    # Domain Layer
│   ├── models/               # Domain models (Pure Python)
│   │   ├── weather.py       # Weather information model
│   │   ├── document/        # Document-related models
│   │   │   └── document.py
│   │   └── file/           # File-related models
│   │       └── file_item.py
│   └── interfaces/          # Interface definitions
│       ├── weather_repository_interface.py
│       ├── document/
│       │   └── document_repository_interface.py
│       └── file/
│           ├── file_repository_interface.py
│           └── file_storage_interface.py
│
├── application/              # Application Layer
│   ├── services/            # Application services
│   │   ├── weather_application_service.py
│   │   └── document/
│   │       └── document_application_service.py
│   ├── dtos/               # DTO objects
│   │   ├── weather/
│   │   │   └── weather_dto.py
│   │   └── file/
│   │       ├── file_upload_dto.py
│   │       └── file_download_dto.py
│   └── mappers/            # Conversion between DTOs and domain models
│       ├── weather_mapper.py
│       └── file_mapper.py
│
└── infrastructure/          # Infrastructure Layer
    ├── repositories/       # Repository implementations
    │   ├── weather_repository_impl.py
    │   └── file_repository_impl.py
    ├── storage/           # Storage implementations
    │   └── file_storage_impl.py
    └── external/          # External API integration
        └── weather_api_client.py
```

## Naming Conventions and File Placement

1. Interfaces
   - Class name: `I{InterfaceName}` (e.g., `IWeatherRepository`)
   - File name: `{interface_name}_interface.py` (e.g., `weather_repository_interface.py`)
   - Location: `domain/interfaces/` directory
   - Description: Interfaces that abstract functionality needed in the domain layer

2. Domain Services
   - Class name: `{ClassName}DomainService` (e.g., `WeatherDomainService`)
   - File name: `{class_name}_domain_service.py` (e.g., `weather_domain_service.py`)
   - Location: `domain/interfaces/` directory
   - Description: Services containing domain business logic

3. Application Services
   - Class name: `{ClassName}ApplicationService` (e.g., `WeatherApplicationService`)
   - File name: `{class_name}_application_service.py` (e.g., `weather_application_service.py`)
   - Location: `application/services/` directory
   - Description: Services implementing use cases

4. Implementation Classes
   - Class name: `{ClassName}Impl` (e.g., `WeatherRepositoryImpl`)
   - File name: `{class_name}_impl.py` (e.g., `weather_repository_impl.py`)
   - Location: `infrastructure/repositories/` or `infrastructure/storage/`
   - Description: Concrete implementations of interfaces

5. DTOs and Mappers
   - DTO class name: `{ModelName}DTO` (e.g., `WeatherDTO`)
   - DTO file name: `{model_name}_dto.py` (e.g., `weather_dto.py`)
   - Mapper class name: `{ModelName}Mapper` (e.g., `WeatherMapper`)
   - Mapper file name: `{model_name}_mapper.py` (e.g., `weather_mapper.py`)
   - Location: `application/dtos/` and `application/mappers/`

## Processing Flow Examples

### 1. File Upload Case

```mermaid
sequenceDrawing
    participant C as Client
    participant R as Router
    participant A as ApplicationService
    participant M as Mapper
    participant D as DomainModel
    participant S as Storage

    C->>R: POST /files/upload
    R->>A: upload_file(dto)
    A->>M: to_domain(dto)
    M->>D: create
    A->>S: save(domain)
    S-->>A: file_id
    A->>M: to_dto(domain)
    M-->>R: FileDTO
    R-->>C: Response
```

### 2. Weather Information Retrieval Case

```mermaid
sequenceDrawing
    participant C as Client
    participant R as Router
    participant A as ApplicationService
    participant D as DomainService
    participant Repo as Repository
    participant API as ExternalAPI

    C->>R: GET /weather
    R->>A: get_weather(location)
    A->>Repo: find(location)
    alt Cache exists
        Repo-->>A: WeatherData
    else No cache
        A->>API: fetch_weather(location)
        API-->>A: WeatherData
        A->>Repo: save(weather)
    end
    A-->>R: WeatherDTO
    R-->>C: Response
```

## Domain Model Implementation

Domain models are implemented in Pure Python with no external dependencies:

```python
class Weather:
    """Weather domain model"""
    def __init__(
        self,
        location: str,
        temperature: float,
        description: str,
        humidity: Optional[float] = None,
        timestamp: datetime = None
    ):
        self.location = location
        self.temperature = temperature
        self.description = description
        self.humidity = humidity
        self.timestamp = timestamp or datetime.now()
```

When interaction with external systems is needed, define interfaces and implement them in the infrastructure layer:

```python
from abc import ABC, abstractmethod
from typing import Optional
from datetime import datetime


# Interface definition (domain/interfaces/weather_repository_interface.py)
class IWeatherRepository(ABC):
    """Interface for weather data repository"""
    @abstractmethod
    async def get_weather(self, location: str) -> Optional[Weather]:
        """Get current weather data for a location"""
        pass

    @abstractmethod
    async def save_weather(self, weather: Weather) -> None:
        """Save weather data"""
        pass


# Interface implementation (infrastructure/repositories/weather_repository_impl.py)
class WeatherRepositoryImpl(IWeatherRepository):
    """Implementation of weather repository using YAML storage"""
    async def get_weather(self, location: str) -> Optional[Weather]:
        try:
            data = await self._load_yaml(location)
            return Weather(
                location=data["location"],
                temperature=data["temperature"],
                humidity=data.get("humidity"),
                description=data["description"],
                timestamp=datetime.fromisoformat(data["timestamp"])
            )
        except FileNotFoundError:
            return None

    async def save_weather(self, weather: Weather) -> None:
        data = {
            "location": weather.location,
            "temperature": weather.temperature,
            "description": weather.description,
            "timestamp": weather.timestamp.isoformat()
        }
        if weather.humidity is not None:
            data["humidity"] = weather.humidity
        await self._save_yaml(weather.location, data)


# DTO definition (application/dtos/weather/weather_dto.py)
class WeatherDTO(BaseModel):
    """Weather data transfer object"""
    location: str
    temperature: float
    humidity: Optional[float]
    description: str
    timestamp: datetime = Field(default_factory=datetime.now)


# Mapper definition (application/mappers/weather_mapper.py)
class WeatherMapper:
    """Mapper between Weather domain model and DTO"""
    @staticmethod
    def to_dto(weather: Weather) -> WeatherDTO:
        return WeatherDTO(
            location=weather.location,
            temperature=weather.temperature,
            humidity=weather.humidity,
            description=weather.description,
            timestamp=weather.timestamp,
        )

    @staticmethod
    def to_domain(dto: WeatherDTO) -> Weather:
        return Weather(
            location=dto.location,
            temperature=dto.temperature,
            humidity=dto.humidity,
            description=dto.description,
            timestamp=dto.timestamp,
        )


# Application service (application/services/weather_application_service.py)
class WeatherApplicationService:
    """Weather application service"""
    def __init__(
        self,
        repository: IWeatherRepository,
        api_client: IWeatherAPIClient
    ):
        self._repository = repository
        self._api_client = api_client

    async def get_weather(self, location: str) -> WeatherDTO:
        """Get weather information for a location"""
        try:
            # First try to get from repository
            weather = await self._repository.get_weather(location)
            if weather:
                return WeatherMapper.to_dto(weather)

            # If not in repository, get from API
            weather = await self._api_client.get_current_weather(location)
            await self._repository.save_weather(weather)
            return WeatherMapper.to_dto(weather)

        except Exception as e:
            raise ValueError(f"Failed to get weather: {str(e)}")



## lint, format, typecheck

### Setup

- Install VSCode extension
   - Please install "Ruff - Python Linter & Formatter".
- Set Ruff as default linter
   - Open command palette (Ctrl+Shift+P)
   - Search for "Python: Select Linter"
   - Select Ruff

### Auto-fix on save (configured in .vscode/settings.json)
- Auto format
- Lint warnings
```
  "[python]": {
    "editor.formatOnSave": true,
    "editor.defaultFormatter": "charliermarsh.ruff",
    "editor.codeActionsOnSave": {
      "source.fixAll": "never",
      "source.organizeImports": "never"
    }
  },
  "ruff.lint.run": "onType"
```

### Technology Selection

- Ruff: linter and formatter. Fast. Replaces black/isort.
- mypy: typecheck.

### Usage Guide

- format
   - Use editor's auto-format
   - Batch fix: make be-format
- lint
  - Occasionally check lint with make be-lint
  - Batch fix: make be-lint-fix
- Type checking is available with make be-check, but not used yet

### CI

- format, lint checks
- type check (stopped)
- Unit Test
