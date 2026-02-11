# 依存性注入（DI）とテストの実践ガイド 🎯

## 1. DIの本質 💉

### 依存性注入とは
```mermaid
graph TD
    subgraph "DIパターン"
        A2[高レベルモジュール] --> C[インターフェース]
        B2[低レベルモジュール] --> C
    end
    subgraph "従来の実装"
        A1[高レベルモジュール] --> B1[低レベルモジュール]
    end
    style A1 fill:#ff9999
    style B1 fill:#ff9999
    style A2 fill:#99ff99
    style B2 fill:#99ff99
    style C fill:#9999ff
```

### DIの3つの柱
| 原則 | 説明 | メリット |
|------|------|----------|
| 依存性の逆転 | 👉 抽象に依存し、具象に依存しない | 疎結合な設計が可能 |
| 制御の反転 | 👉 オブジェクト生成を外部に委ねる | テストが容易になる |
| 依存性の注入 | 👉 必要な依存を外部から注入 | 柔軟な実装の切り替え |

## 2. FastAPIにおけるDI 🚀

### DIの基本パターン
```mermaid
graph LR
    A[Router] --> |Depends| B[DIコンテナ]
    B --> |生成| C[Service]
    C --> |注入| D[Repository]
    style A fill:#ff9999
    style B fill:#99ff99
    style C fill:#9999ff
    style D fill:#ffff99
```

### 実装パターン
| パターン | 使用場面 | 例 |
|---------|----------|-----|
| コンストラクタ注入 | ⭐ クラスの依存関係 | `WeatherService(repository)` |
| メソッド注入 | ⭐ エンドポイント | `get_weather(service: Depends())` |
| プロパティ注入 | ⭐ 任意のタイミング | `service.repository = repo` |

## 3. インターフェースの威力 💪

### インターフェース設計
```mermaid
graph TD
    subgraph "抽象化の例"
        A[WeatherService<br>インターフェース]
        B[本番実装] --> A
        C[テスト実装] --> A
        D[将来の実装] --> A
    end
    style A fill:#ff9999
    style B fill:#99ff99
    style C fill:#99ff99
    style D fill:#99ff99
```

### インターフェースのメリット
| メリット | 説明 | 実現方法 |
|---------|------|----------|
| 抽象化 | 👉 実装の詳細を隠蔽 | ABCクラスの活用 |
| 差し替え | 👉 実装の切り替えが容易 | 依存性の注入 |
| テスト性 | 👉 モックの作成が容易 | インターフェースの実装 |

## 4. テストの実践 🧪

### テストの階層構造
```mermaid
graph TD
    subgraph "テストの種類"
        A[単体テスト] --> D[カバレッジ]
        B[統合テスト] --> D
        C[E2Eテスト] --> D
        E[モック] --> A
        E --> B
        F[実際の依存] --> C
    end
    style A fill:#ff9999
    style B fill:#99ff99
    style C fill:#9999ff
    style D fill:#ffff99
    style E fill:#ff99ff
    style F fill:#99ffff
```

### テスト戦略
| レベル | 目的 | DIの活用方法 |
|--------|------|-------------|
| 単体テスト | 🎯 個別機能の検証 | モックの注入 |
| 統合テスト | 🔄 連携の検証 | 部分的なモック |
| E2Eテスト | 🌐 全体の検証 | 実際の依存関係 |

## 5. 実践的なポイント ⭐

### DIコンテナの設計
```mermaid
graph TD
    A[アプリケーション] --> B[DIコンテナ]
    B --> C[本番設定]
    B --> D[テスト設定]
    style A fill:#ff9999
    style B fill:#99ff99
    style C fill:#9999ff
    style D fill:#9999ff
```

### 実装のチェックポイント
| フェーズ | チェック項目 | 重要度 |
|---------|-------------|--------|
| 設計時 | ✅ インターフェースの適切な抽象化 | ⭐⭐⭐ |
| 実装時 | ✅ 依存関係の明確な定義 | ⭐⭐⭐ |
| テスト時 | ✅ モックの適切な使用 | ⭐⭐ |
| 運用時 | ✅ DIコンテナの管理 | ⭐⭐ |
