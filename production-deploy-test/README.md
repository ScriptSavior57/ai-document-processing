# 🚀 Blueprint Analyze - Sample Applications

このリポジトリには、Blueprint Analyzeのフロントエンド（nginx）とバックエンド（FastAPI）のサンプルアプリケーションが含まれています。

## 📋 概要

- **Frontend**: nginx + 静的HTML/JavaScript
- **Backend**: FastAPI + Python
- **Infrastructure**: AWS ECS + ECR

## 🏗️ プロジェクト構成

```
test-connectivity/
├── frontend/               # フロントエンドアプリケーション
│   ├── Dockerfile         # nginx用Dockerfile
│   ├── nginx.conf         # nginx設定
│   ├── index.html         # メインHTML
│   └── app.js            # JavaScript（API呼び出し）
├── backend/               # バックエンドアプリケーション
│   ├── Dockerfile         # FastAPI用Dockerfile
│   ├── requirements.txt   # Python依存関係
│   └── main.py           # FastAPIアプリケーション
├── scripts/               # デプロイメントスクリプト
│   ├── frontend-deploy.sh # フロントエンドデプロイ
│   ├── backend-deploy.sh  # バックエンドデプロイ
│   ├── deploy-all.sh     # 全体デプロイ
│   └── test-local.sh     # ローカルビルドテスト
└── report/               # ドキュメント
    └── plans-0621-sample-app-deployment.v1.ja.md
```

## 🚀 クイックスタート

### 前提条件

- Docker Desktop がインストールされていること
- AWS CLI がインストールされていること
- AWS認証情報（アクセスキー）があること

### 1. リポジトリのクローン

```bash
git clone <repository-url>
cd test-connectivity
```

### 2. AWS認証情報の設定

```bash
# 環境変数ファイルをコピー
cp env.example .env

# .envファイルを編集してAWS認証情報を設定
# AWS_ACCESS_KEY_ID と AWS_SECRET_ACCESS_KEY を実際の値に置き換える
nano .env
```

### 3. スクリプトに実行権限を付与

```bash
chmod +x scripts/*.sh
```

### 4. デプロイ実行

#### 全体デプロイ（推奨）

```bash
./scripts/deploy-all.sh
```

#### 個別デプロイ

```bash
# バックエンドのみ
./scripts/backend-deploy.sh

# フロントエンドのみ
./scripts/frontend-deploy.sh
```

## 🌐 アプリケーションURL

デプロイ後、以下のURLでアクセス可能です：

- **Frontend**: https://dev.blueprint-analyze.com/
- **Backend API**: https://api.dev.blueprint-analyze.com/
- **API Documentation**: https://api.dev.blueprint-analyze.com/docs

## 🧪 動作確認

### ヘルスチェック

```bash
# Frontend
curl https://dev.blueprint-analyze.com/health

# Backend
curl https://api.dev.blueprint-analyze.com/health
```

### APIテスト

```bash
# サンプルデータ取得
curl https://api.dev.blueprint-analyze.com/api/sample

# API情報取得
curl https://api.dev.blueprint-analyze.com/api/info
```

## 📝 アプリケーション詳細

### Frontend

- **技術**: nginx 1.25 (Alpine Linux)
- **機能**:
  - Material Design UIを使用したモダンなインターフェース
  - バックエンドAPIへのAjax呼び出し
  - リアルタイム接続ステータス表示
  - ヘルスチェック機能

### Backend

- **技術**: FastAPI 0.109.0 + Python 3.11
- **エンドポイント**:
  - `/` - ルートエンドポイント（API情報）
  - `/health` - ヘルスチェック
  - `/api/sample` - サンプルデータ返却
  - `/api/info` - API詳細情報
  - `/api/echo` - エコーエンドポイント（デバッグ用）
  - `/docs` - Swagger UI
  - `/redoc` - ReDoc

## 🔧 ローカル開発

### Frontend

```bash
cd frontend
docker build -t frontend-local .
docker run -p 8080:80 frontend-local
# http://localhost:8080 でアクセス
```

### Backend

```bash
cd backend
pip install -r requirements.txt
python main.py
# http://localhost:8000 でアクセス
```

## 📊 デプロイ状況確認

### ECSサービスステータス

```bash
# Frontend
aws ecs describe-services \
    --cluster webservice-cluster \
    --services app-project-ecs-frontend-service \
    --region ap-northeast-1

# Backend
aws ecs describe-services \
    --cluster webservice-cluster \
    --services app-project-ecs-backend-service \
    --region ap-northeast-1
```

### ログ確認

```bash
# 最新のタスクIDを取得
aws ecs list-tasks \
    --cluster webservice-cluster \
    --service-name app-project-ecs-frontend-service \
    --region ap-northeast-1

# CloudWatch Logsでログを確認
aws logs tail /ecs/webservice-cluster --follow
```

## 🛠️ トラブルシューティング

### デプロイが失敗する場合

1. **AWS認証確認**
   ```bash
   aws sts get-caller-identity
   ```

2. **ECRログイン再実行**
   ```bash
   aws ecr get-login-password --region ap-northeast-1 | \
   docker login --username AWS --password-stdin \
   109736156248.dkr.ecr.ap-northeast-1.amazonaws.com
   ```

3. **Dockerイメージ確認**
   ```bash
   docker images
   ```

### CORSエラーが発生する場合

バックエンドの `main.py` でCORS設定を確認：
- フロントエンドのURLが `allow_origins` に含まれているか
- 必要に応じて設定を更新し、再デプロイ

### 502 Bad Gatewayエラー

1. ECSタスクが正常に起動しているか確認
2. ターゲットグループのヘルスチェック状態を確認
3. セキュリティグループの設定を確認

## 📄 ライセンス

このプロジェクトは内部使用のみを目的としています。

## 👥 サポート

問題が発生した場合は、開発チームまでご連絡ください。 