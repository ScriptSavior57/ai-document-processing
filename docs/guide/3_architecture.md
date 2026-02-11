# クリーンアーキテクチャ実装ガイド 🏗️

## アーキテクチャ概要 📊

```mermaid
graph TD
    A[Presentation Layer<br/>外部インターフェース] --> B[Application Layer<br/>ユースケース]
    B --> C[Domain Layer<br/>ビジネスルール]
    B --> D[Infrastructure Layer<br/>外部連携]
    D --> C
    
    style A fill:#ff9999
    style B fill:#99ff99
    style C fill:#9999ff
    style D fill:#ffff99
```

## 各レイヤーの実装ガイド 📝

### 1. Domain Layer（ドメイン層）💎
場所: `app/domain/`

#### モデルの実装例 ⭐⭐⭐
```python
# app/domain/models/weather.py
class WeatherData(BaseModel):
    """天気データのドメインモデル"""
    location: str
    temperature: float
```

#### インターフェースの実装例 ⭐⭐⭐
```python
# app/domain/interfaces/weather_service.py
class WeatherService(ABC):
    """天気サービスのインターフェース"""
    @abstractmethod
    async def get_weather(self, location: str) -> WeatherResponse:
        pass
```

📝 **実装のポイント**
- ビジネスルールをここに定義
- 外部依存のないピュアなドメインモデル
- インターフェースで実装を抽象化

### 2. Application Layer（アプリケーション層）⚙️
場所: `app/application/`

#### サービスの実装例 ⭐⭐⭐
```python
# app/application/services/weather_service.py
class WeatherServiceImpl(WeatherService):
    def __init__(self, repository: WeatherRepository, api_client: WeatherAPIClient):
        self.repository = repository
        self.api_client = api_client
```

📝 **実装のポイント**
- ユースケースの実装
- 依存性の注入を受け入れる
- ドメインのインターフェースを実装

### 3. Infrastructure Layer（インフラ層）🔧
場所: `app/infrastructure/`

#### リポジトリの実装例 ⭐⭐⭐
```python
# app/infrastructure/repositories/yaml_weather_repository.py
class YAMLWeatherRepository(WeatherRepository):
    """YAML永続化の実装"""
    async def save_weather_data(self, weather_data: WeatherData) -> None:
        # YAMLファイルへの保存処理
```

#### 外部APIクライアントの実装例 ⭐⭐⭐
```python
# app/infrastructure/external/weather_api_client.py
class WeatherAPIClient:
    """外部天気APIとの通信"""
    async def get_current_weather(self, location: str) -> WeatherData:
        # 外部APIとの通信処理
```

📝 **実装のポイント**
- 外部システムとの連携を実装
- ドメインのインターフェースを実装
- 技術的な詳細をここに隠蔽

### 4. Presentation Layer（プレゼンテーション層）📱
場所: `app/presentation/`

#### ルーターの実装例 ⭐⭐⭐
```python
# app/presentation/routes/weather_router.py
@router.get("/get")
async def get_weather(
    location: str,
    weather_service: WeatherService = Depends(get_weather_service)
) -> WeatherResponse:
    return await weather_service.get_weather(location)
```

📝 **実装のポイント**
- エンドポイントの定義
- リクエスト/レスポンスの処理
- 依存性の注入

## 依存性の注入フロー 💉

```mermaid
sequenceDiagram
    participant Router
    participant DI
    participant Service
    participant Repository
    
    Router->>DI: Depends(get_weather_service)
    DI->>Repository: Create Repository
    DI->>Service: Create Service with Repository
    Service-->>Router: Return Service Instance
```

## 実装時のチェックリスト ✅

### Domain Layer
- [ ] モデルは外部依存を持っていないか
- [ ] インターフェースは抽象的か
- [ ] ビジネスルールが明確か

### Application Layer
- [ ] 依存性は注入で受け取っているか
- [ ] ユースケースは明確か
- [ ] ドメインのインターフェースを実装しているか

### Infrastructure Layer
- [ ] 外部システムの詳細が隠蔽されているか
- [ ] ドメインのインターフェースを実装しているか
- [ ] エラーハンドリングは適切か

### Presentation Layer
- [ ] エンドポイントは適切に定義されているか
- [ ] バリデーションは適切か
- [ ] 依存性の注入は適切か

## ディレクトリ構造 📁

```
app/
├── domain/           # ドメイン層
│   ├── models/      # ドメインモデル
│   └── interfaces/  # インターフェース
├── application/     # アプリケーション層
│   └── services/    # ユースケース実装
├── infrastructure/  # インフラ層
│   ├── repositories/ # 永続化
│   └── external/    # 外部連携
└── presentation/    # プレゼンテーション層
    └── routes/      # エンドポイント
