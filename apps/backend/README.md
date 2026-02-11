# Backend Architecture

## アーキテクチャ概要

このプロジェクトはクリーンアーキテクチャに基づいて設計されています。主に以下の3つの層で構成されています：

1. ドメイン層 (Domain Layer)
   - ビジネスロジックの中心
   - 他の層から依存される側（上位概念）
   - 外部依存を持たないPure Pythonで実装

2. アプリケーション層 (Application Layer)
   - ユースケースの実装
   - ドメインオブジェクトの操作
   - DTOとドメインオブジェクトの変換

3. インフラストラクチャ層 (Infrastructure Layer)
   - 外部システムとの連携
   - データベースアクセス
   - ストレージ操作

## 依存性の方向

依存性逆転の原則（DIP）に従い、以下のような依存関係を持ちます：

```
Infrastructure Layer → Domain Layer ← Application Layer
```

例：
- ドメイン層では「こういう機能が欲しい」というインターフェースを定義
- インフラ層でそのインターフェースを具体的に実装
- これによりドメイン層（ビジネスロジック）はインフラ層の具体的な実装に依存しない

## ディレクトリ構造

```
app/
├── domain/                    # ドメイン層
│   ├── models/               # ドメインモデル（Pure Python）
│   │   ├── weather.py       # 天気情報モデル
│   │   ├── document/        # ドキュメント関連モデル
│   │   │   └── document.py
│   │   └── file/           # ファイル関連モデル
│   │       └── file_item.py
│   └── interfaces/          # インターフェース定義
│       ├── weather_repository_interface.py
│       ├── document/
│       │   └── document_repository_interface.py
│       └── file/
│           ├── file_repository_interface.py
│           └── file_storage_interface.py
│
├── application/              # アプリケーション層
│   ├── services/            # アプリケーションサービス
│   │   ├── weather_application_service.py
│   │   └── document/
│   │       └── document_application_service.py
│   ├── dtos/               # DTOオブジェクト
│   │   ├── weather/
│   │   │   └── weather_dto.py
│   │   └── file/
│   │       ├── file_upload_dto.py
│   │       └── file_download_dto.py
│   └── mappers/            # DTOとドメインモデルの変換
│       ├── weather_mapper.py
│       └── file_mapper.py
│
└── infrastructure/          # インフラストラクチャ層
    ├── repositories/       # リポジトリ実装
    │   ├── weather_repository_impl.py
    │   └── file_repository_impl.py
    ├── storage/           # ストレージ実装
    │   └── file_storage_impl.py
    └── external/          # 外部API連携
        └── weather_api_client.py
```

## 命名規則とファイル配置

1. インターフェース
   - クラス名: `I{インターフェース名}` (例: `IWeatherRepository`)
   - ファイル名: `{インターフェース名}_interface.py` (例: `weather_repository_interface.py`)
   - 配置: `domain/interfaces/`ディレクトリ
   - 説明: ドメイン層で必要な機能を抽象化したインターフェース

2. ドメインサービス
   - クラス名: `{クラス名}DomainService` (例: `WeatherDomainService`)
   - ファイル名: `{クラス名}_domain_service.py` (例: `weather_domain_service.py`)
   - 配置: `domain/interfaces/`ディレクトリ
   - 説明: ドメインのビジネスロジックを含むサービス

3. アプリケーションサービス
   - クラス名: `{クラス名}ApplicationService` (例: `WeatherApplicationService`)
   - ファイル名: `{クラス名}_application_service.py` (例: `weather_application_service.py`)
   - 配置: `application/services/`ディレクトリ
   - 説明: ユースケースを実装するサービス

4. 実装クラス
   - クラス名: `{クラス名}Impl` (例: `WeatherRepositoryImpl`)
   - ファイル名: `{クラス名}_impl.py` (例: `weather_repository_impl.py`)
   - 配置: `infrastructure/repositories/`または`infrastructure/storage/`
   - 説明: インターフェースの具体的な実装

5. DTOとマッパー
   - DTOクラス名: `{モデル名}DTO` (例: `WeatherDTO`)
   - DTOファイル名: `{モデル名}_dto.py` (例: `weather_dto.py`)
   - マッパークラス名: `{モデル名}Mapper` (例: `WeatherMapper`)
   - マッパーファイル名: `{モデル名}_mapper.py` (例: `weather_mapper.py`)
   - 配置: `application/dtos/`と`application/mappers/`

## 処理フローの例

### 1. ファイルアップロードの場合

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

### 2. 天気情報取得の場合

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
    alt キャッシュあり
        Repo-->>A: WeatherData
    else キャッシュなし
        A->>API: fetch_weather(location)
        API-->>A: WeatherData
        A->>Repo: save(weather)
    end
    A-->>R: WeatherDTO
    R-->>C: Response
```

## ドメインモデルの実装

ドメインモデルはPure Pythonで実装し、外部依存を持たないようにします：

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

外部とのやり取りが必要な場合は、インターフェースを定義してインフラ層で実装します：

```python
from abc import ABC, abstractmethod
from typing import Optional
from datetime import datetime


# インターフェース定義（domain/interfaces/weather_repository_interface.py）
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


# インターフェース実装（infrastructure/repositories/weather_repository_impl.py）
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


# DTOの定義（application/dtos/weather/weather_dto.py）
class WeatherDTO(BaseModel):
    """Weather data transfer object"""
    location: str
    temperature: float
    humidity: Optional[float]
    description: str
    timestamp: datetime = Field(default_factory=datetime.now)


# マッパーの定義（application/mappers/weather_mapper.py）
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


# アプリケーションサービス（application/services/weather_application_service.py）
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

### セットアップ

- VScode拡張機能のインストール
   - "Ruff - Python Linter & Formatter"をインストールしてください。
- Ruffをデフォルトのリンターとして設定
   - コマンドパレットを開く(Ctrl+Shift+P)
   - "Python: Select Linter"を検索
   - Ruffを選択

### 保存時の自動修正(.vscode/settings.jsonで設定済み)
- 自動フォーマット
- lint警告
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

### 技術選定

- Ruff: linterとformatter。速い。black/isortから置き換え。
- mypy: typecheck。

### 使用ガイド

- format
   - editorの自動フォーマットを利用
   - 一括修正：make be-format
- lint
  - たまにmake be-lintでlintチェック
  - 一括修正：make be-lint-fix
- typeチェックはmake be-checkで可能だが、まだ利用しない

### CI

- format, lintチェック
- typeチェック (停止中)
- Unit Test