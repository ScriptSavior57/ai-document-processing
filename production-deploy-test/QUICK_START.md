# 🚀 クイックスタートガイド

## 📋 デプロイ手順（3ステップ）

### 1️⃣ create env
```bash
cp env.example .env
```

### 2️⃣ add keys to env
```bash
# .env ファイルを編集
nano .env

AWS_ACCESS_KEY_ID=XXX      # ← ここにAccess key IDを入力
AWS_SECRET_ACCESS_KEY=YYY  # ← ここにSecret access keyを入力
```

### 3️⃣  deply
```bash
# 全体デプロイ
./scripts/deploy-all.sh

# または個別デプロイ
./scripts/backend-deploy.sh   # バックエンドのみ
./scripts/frontend-deploy.sh  # フロントエンドのみ
```

## ✅ check from browser


- **Frontend**: https://dev.blueprint-analyze.com/
- **API Docs**: https://api.dev.blueprint-analyze.com/docs
