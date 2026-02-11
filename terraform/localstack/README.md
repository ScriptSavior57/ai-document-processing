# LocalStack Lambda/SQS/Step Functions 統合

このディレクトリは、LocalStack環境でLambda、SQS、Step Functions、AWS Batchを統合的に管理するためのTerraform設定を含んでいます。

## 🚀 クイックスタート

### 1. 初期セットアップ

```bash
# LocalStack環境を起動
make local-up

# Lambda関数をデプロイ
make local-lambda-deploy
```

### 2. 動作確認

```bash
# Lambda関数の確認
make local-lambda-list

# SQSキューの確認
make local-sqs-list

# Step Functionsの確認
make local-stepfunc-list
```

### 3. テスト実行

```bash
# SQS経由でLambdaをテスト
make local-lambda-test

# Step Functionsを実行
make local-stepfunc-start
```

## 📁 ディレクトリ構造

```
terraform/localstack/
├── main.tf                    # プロバイダー設定
├── variables.tf               # 変数定義
├── sqs.tf                     # SQSリソース
├── lambda.tf                  # Lambda関数とIAMロール
├── stepfunctions.tf           # Step Functions定義
├── batch.tf                   # AWS Batch設定
├── outputs.tf                 # 出力値
├── terraform.tfvars.example   # 環境変数サンプル
└── README.md                  # このファイル
```

## 🛠️ 設定

### 環境変数設定

```bash
# terraform.tfvarsを作成
cp terraform.tfvars.example terraform.tfvars

# 必要に応じて値を編集
vim terraform.tfvars
```

### 主要な設定項目

| 変数名 | 説明 | デフォルト値 |
|--------|------|--------------|
| `environment` | 環境名 | `local` |
| `localstack_endpoint` | LocalStackエンドポイント | `http://localhost:4566` |
| `lambda_function_name` | Lambda関数名 | `batch-listener` |
| `sqs_queue_name` | SQSキュー名 | `batchSQS` |
| `step_function_name` | Step Functions名 | `file-processing-pipeline` |

## 🔧 Makeコマンド一覧

### Lambda関連

```bash
make local-lambda-build    # Lambdaパッケージをビルド
make local-lambda-deploy   # Lambdaをデプロイ
make local-lambda-update   # Lambda関数を更新
make local-lambda-test     # Lambdaをテスト
make local-lambda-logs     # Lambdaログを表示
make local-lambda-list     # Lambda関数一覧
```

### SQS関連

```bash
make local-sqs-list        # SQSキュー一覧
make local-sqs-send        # テストメッセージ送信
make local-sqs-receive     # メッセージ受信
make local-sqs-purge       # キューをクリア
```

### Step Functions関連

```bash
make local-stepfunc-list      # State Machine一覧
make local-stepfunc-start     # 実行開始
make local-stepfunc-describe  # 詳細表示
```

### Terraform関連

```bash
make local-tf-init         # Terraform初期化
make local-tf-plan         # 実行計画確認
make local-tf-apply        # リソース作成
make local-tf-destroy      # リソース削除
make local-tf-output       # 出力値表示
```

## 🔄 データフロー

```
1. Backend API → Step Functions実行開始
2. Step Functions → Batch Job実行
3. Batch Job → SQSにメッセージ送信
4. SQS → Lambda関数トリガー
5. Lambda → MySQLデータベース更新
```

## 🌐 Backend APIとの統合

### Step Functions実行開始

```python
# POST /api/v1/step-functions/start-execution
{
    "project_id": "P00001",
    "generation_id": "G12345",
    "input_data": {
        "file_path": "s3://bucket/path/to/file"
    }
}
```

### 実行状態確認

```python
# GET /api/v1/step-functions/execution-status/{execution_arn}
```

### 実行停止

```python
# POST /api/v1/step-functions/stop-execution/{execution_arn}
```

## 🐛 トラブルシューティング

### Lambda関数がトリガーされない

```bash
# SQSキューを確認
make local-sqs-receive

# Lambda関数のログを確認
make local-lambda-logs
```

### Step Functions実行エラー

```bash
# State Machine定義を確認
make local-stepfunc-describe

# CloudWatch Logsを確認（LocalStack内）
docker exec localstack awslocal logs tail /aws/states/file-processing-pipeline
```

### MySQL接続エラー

Lambda関数がDocker network内からMySQLに接続できることを確認:

```bash
# docker-compose.local.ymlでLAMBDA_DOCKER_NETWORKが設定されているか確認
grep LAMBDA_DOCKER_NETWORK docker-compose.local.yml
```

## 📝 開発・デバッグ

### Lambda関数の変更

1. `deployment/dev/lambda/batch-listener.py`を編集
2. `make local-lambda-update`で更新
3. `make local-lambda-test`でテスト

### Step Functions定義の変更

1. `terraform/localstack/stepfunctions.tf`を編集
2. `make local-tf-apply`で適用
3. `make local-stepfunc-start`でテスト

## 🔍 詳細情報

- [LocalStack Documentation](https://docs.localstack.cloud/)
- [AWS Lambda Documentation](https://docs.aws.amazon.com/lambda/)
- [AWS Step Functions Documentation](https://docs.aws.amazon.com/step-functions/)
- [Terraform AWS Provider](https://registry.terraform.io/providers/hashicorp/aws/latest/docs) 