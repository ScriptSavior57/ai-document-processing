#!/bin/bash
set -ex

#
# GCP: ユーザーアカウントで`gcloud auth`完了後に実行する(owner権限必須)
# Azure: ユーザーアカウントで`az login`完了後に実行する(owner権限必須)
#

AZURE_TENANT_ID=

###
# Azure Configuration
###
# サービスプリンシパル作成
az ad sp create-for-rbac --name "terraform-sp" --role Contributor --scopes /subscriptions/$AZURE_TENANT_ID
