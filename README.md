# backend-repo

バックエンドAPIアプリケーションのリポジトリです。

## 概要

- **ランタイム**: Python
- **デプロイ先**: Amazon ECS Fargate (`dev-api-service`)
- **コンテナレジストリ**: Amazon ECR (`backend-app`)
- **デプロイ方式**: ECS Native Blue/Green デプロイ

---

## ディレクトリ構成

```
backend-repo/
├── src/
│   └── main.py          # アプリケーションコード
├── tests/
│   └── test_main.py     # テストコード
├── Dockerfile           # コンテナイメージ定義
├── requirements.txt     # Python依存パッケージ
└── buildspec.yml        # AWS CodeBuild 設定
```

---

## CI/CD フロー

### 開発環境（自動デプロイ）

```
[このリポジトリの test ブランチへ push / PR merge]
        │
        ▼（CodeBuild webhook が自動発火）
[CodeBuild: backend-build]
        ├─ pytest tests/                           # テスト実行
        ├─ docker build & push → ECR              # イメージビルド・プッシュ
        ├─ aws ecs register-task-definition        # 新タスク定義登録（イメージ差替え）
        └─ aws ecs update-service                  # ECS Native Blue/Green デプロイ発動
```

| ブランチ | トリガー | 対象環境 |
|---------|---------|---------|
| `dev`  | CodeBuild webhook（push / PR merge） | 開発環境 |
| `release`  | CodePipeline（手動承認あり） | 本番環境 |

> ⚠️ `dev` ブランチへの push は自動デプロイされます。意図しない変更を push しないよう注意してください。

---

## ECS Native Blue/Green デプロイについて

このリポジトリの変更は ECS Native Blue/Green デプロイによって本番トラフィックに反映されます。

1. `aws ecs update-service` で新しいタスク定義を指定
2. ECS が自動的に Green（新バージョン）のタスクセットを起動
3. ALB リスナールールが Blue（旧）→ Green（新）にトラフィックを切り替え
4. 一定時間後、Blue タスクセットが終了

**ロールバック**: ECSコンソールまたはCLIで `aws ecs update-service --task-definition <前のリビジョンARN>` を実行

---

## ローカル開発

```bash
# 依存パッケージのインストール
pip install -r requirements.txt

# テスト実行
pytest tests/

# Docker イメージビルド（ローカル確認）
docker build -t backend-app:local .
docker run -p 3000:3000 backend-app:local

# アプリ動作確認
curl http://localhost:3000/health
```

---

## 環境変数（CodeBuild）

| 変数名 | 値 | 説明 |
|-------|---|------|
| `IMAGE_REPO_NAME` | `backend-app` | ECR リポジトリ名 |
| `CONTAINER_NAME` | `api-container` | ECS コンテナ名 |
| `TASK_DEFINITION_FAMILY` | `dev-api-task` | ECS タスク定義ファミリー名 |
| `CLUSTER_NAME` | `dev-ecs-cluster` | ECS クラスター名 |
| `SERVICE_NAME` | `dev-api-service` | ECS サービス名 |
| `DOCKERHUB_USERNAME` | SSM参照 | Docker Hub ユーザー名 |
| `DOCKERHUB_TOKEN` | SSM参照 | Docker Hub アクセストークン |

---

## インフラ管理

インフラ（ECS クラスター、ALB、ECR、IAM ロール等）は別リポジトリで管理されています。

- **infra-repo**: `awsecs-pj` (CDK)
- インフラの変更は `awsecs-pj` リポジトリで行い、`cdk deploy` でデプロイしてください。
