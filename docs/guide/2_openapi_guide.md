# OpenAPI (Swagger UI) 使用ガイド 📚

## アクセス方法 🌐

1. アプリケーションを起動
```bash
make up-d  # バックグラウンドで起動
```

2. Swagger UIにアクセス
```bash
make open  # http://localhost:8000/docs が開きます
```

## Swagger UIの使い方 🔍

### 1. エンドポイントの一覧表示 📋

- 各エンドポイントは機能ごとにタグでグループ化されています
- 現在利用可能なタグ:
  - weather: 天気情報関連のAPI

### 2. エンドポイントの詳細表示 🔎

1. エンドポイントの行をクリック
   - リクエストパラメータの説明
   - レスポンスの形式
   - 実行例が表示されます

### 3. APIの実行方法 🚀

1. 「Try it out」ボタンをクリック
2. パラメータを入力
3. 「Execute」ボタンをクリック
4. レスポンスを確認

## 利用可能なエンドポイント 🛣️

### GET /weather/get

天気情報を取得します。

**パラメータ例**:
```json
{
  "location": "Tokyo"
}
```

**レスポンス例**:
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

### GET /weather/search

日時を指定して天気情報を検索します。

**パラメータ例**:
```json
{
  "location": "Tokyo",
  "date": "2023-12-10T12:00:00"
}
```

## レスポンスの見方 👀

### ステータスコード
- 200: リクエスト成功
- 400: リクエストパラメータが不正
- 500: サーバーエラー

### レスポンスヘッダー
- Content-Type: application/json
- Access-Control-Allow-Origin: *

## トラブルシューティング 🔧

### よくあるエラー

1. Invalid date format
   - 日付形式が正しくない
   - 正しい形式: "YYYY-MM-DDThh:mm:ss"

2. Location not found
   - 指定した場所が見つからない
   - 正しい場所名を確認してください

## Tips & Tricks 💡

1. **Schema表示**
   - 各エンドポイントの「Schema」タブで詳細なデータ構造を確認できます

2. **curl コマンドの生成**
   - リクエストを実行後、生成されたcurlコマンドをコピーして再利用できます

3. **レスポンスの保存**
   - レスポンスは「Download」ボタンでJSONファイルとして保存可能です
