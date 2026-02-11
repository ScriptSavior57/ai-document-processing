# Document Check サンプル実装API - 使用ガイド 📚

## はじめに 🚀

### 必要条件
- Docker 🐳
- Make

### インストールと設定

```bash
# Dockerイメージのビルド
make build

# アプリケーションの起動
make up-d
```

APIは `http://localhost:8000` で利用可能になります 🌐

## APIエンドポイント 🛣️

### 1. 天気情報の取得 ☀️
```http
GET /weather/get?location={location}
```

| パラメータ | 型 | 説明 | 例 |
|-----------|------|-------------|----------|
| location | string | 場所の名前 | "Tokyo" |

#### レスポンス形式
```json
{
  "data": {
    "location": "Tokyo",
    "temperature": 25.5,
    "humidity": 60.0,
    "description": "晴れ",
    "timestamp": "2023-12-10T12:00:00"
  },
  "source": "cache",
  "cached": true
}
```

### 2. 天気情報の検索 🔍
```http
GET /weather/search?location={location}&date={date}
```

| パラメータ | 型 | 説明 | 例 |
|-----------|------|-------------|----------|
| location | string | 場所の名前 | "Tokyo" |
| date | string | 日時（ISO形式・任意） | "2023-12-10T12:00:00" |

#### レスポンス形式
```json
{
  "data": {
    "location": "Tokyo",
    "temperature": 25.5,
    "humidity": 60.0,
    "description": "晴れ",
    "timestamp": "2023-12-10T12:00:00"
  },
  "source": "api",
  "cached": false
}
```

## データの永続化 💾
- 取得した天気データは自動的にYAMLファイルとして `data/weather/` ディレクトリに保存されます
- 同じ場所の天気を再度リクエストする場合、キャッシュされたデータが返却されます

## 開発用コマンド 🛠️

| コマンド | 説明 |
|---------|------|
| `make build` | 開発用Dockerイメージをビルド |
| `make run` | アプリケーションをDockerで起動 |
| `make test` | テストを実行 |
| `make install` | 依存関係をインストール |
| `make clean` | 生成されたファイルを削除 |
| `make dev` | 開発サーバーを直接起動 |
| `make docs` | OpenAPIドキュメントを生成 |
