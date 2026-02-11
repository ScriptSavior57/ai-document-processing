# terraformについて

## 解説

以下の環境へとデプロイするためのterraformが存在する

* 開発環境 (dev)
* 本番環境 (prod)

また、デプロイするための条件は以下

* デプロイ先のプロジェクトが既に存在していること
* プロジェクトに請求先アカウントが紐づけられていること
(本terraformではGCP上のプロジェクトを作成しない。)

## 初期インストール手順

1. `initialize.sh`の変数を各プロジェクト向けに修正して初回利用時のみ実行 **手動実行**
2. `terraform init`, `terraform plan`を実行してチェック

## Terraformによるリソースの作成

```bash
cd envs/dev #  - 検証環境
# cd envs/prod - 本番環境
terraform init
terraform apply  # 全リソース展開

```
