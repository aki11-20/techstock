# TechStock - 技術記事収集・管理システム

Forem API（DEV Community）を利用して技術記事を検索し、
必要な記事を保存・管理できるWebアプリケーションです。

Python・Flaskを使用し、外部API連携、データベース設計、
非同期通信、例外処理、自動テストを含むWebアプリケーション開発に取り組みました。

## 開発目的

技術記事の収集・閲覧・管理を一元化し、
日々の技術学習を効率化することを目的としています。

また、Pythonによるバックエンド開発の理解を深めるため、
機能実装だけでなく、保守性・安全性・テスト容易性を意識して開発しました。

## アプリケーション画面

### ダッシュボード

保存記事数、既読・未読、お気に入り、本日の保存件数、
API検索の成功・失敗件数を確認できます。

![ダッシュボード](docs/screenshots/dashboard.png)

### 外部記事検索

Forem APIから技術記事を検索し、検索結果の表示、
ページ切り替え、記事の保存を非同期通信で行います。

![外部記事検索](docs/screenshots/external-articles.png)

### 保存記事一覧

保存した記事を複数の検索条件で絞り込めます。
既読状態・お気に入り状態は画面遷移なしで更新できます。

![保存記事一覧](docs/screenshots/saved-articles.png)

### 記事詳細

記事の概要、著者、タグ、公開日時、保存日時、
元記事URLなどを確認できます。

![記事詳細](docs/screenshots/article-detail.png)

### API検索履歴

外部APIの検索条件、取得件数、HTTPステータス、
検索日時、通信結果などを確認できます。

![API検索履歴](docs/screenshots/api-search-histories.png)

通信エラー発生時も履歴を記録し、失敗原因を確認できます。

![API通信エラー履歴](docs/screenshots/api-search-errors.png)

## 使用技術

| 分類                 | 技術・ライブラリ                           |
| -------------------- | ------------------------------------------ |
| 開発言語             | Python 3.14.7                              |
| Webフレームワーク    | Flask 3.1.3                                |
| データベース         | MySQL 8.4.11                               |
| ORM                  | SQLAlchemy 2.0.52 / Flask-SQLAlchemy 3.1.1 |
| マイグレーション     | Flask-Migrate 4.1.0 / Alembic              |
| DB接続               | PyMySQL                                    |
| テンプレートエンジン | Jinja2                                     |
| フロントエンド       | HTML / CSS / JavaScript                    |
| 非同期通信           | Fetch API                                  |
| 外部API              | Forem API                                  |
| HTTPクライアント     | requests                                   |
| 環境変数管理         | python-dotenv                              |
| テスト               | pytest 9.1.1                               |
| バージョン管理       | Git                                        |
| 開発環境             | macOS / VSCode / venv                      |

## 主な機能

### 外部記事検索

- キーワードによる技術記事検索
- 検索対象期間の指定
- 検索結果の非同期表示
- 非同期ページ切り替え
- 外部記事の保存
- 保存済み記事の判定・重複保存防止

### 保存記事管理

- 保存記事一覧表示
- タイトル・著者・タグによる検索
- 公開日の範囲指定
- 既読状態・お気に入り状態による絞り込み
- 複数条件を組み合わせた検索
- 記事詳細表示
- 既読・未読状態の非同期更新
- お気に入り状態の非同期更新

### API検索履歴・ダッシュボード

- API検索条件の記録
- API通信結果・取得件数の記録
- HTTPステータス・エラー内容の記録
- API検索履歴の一覧表示
- 保存記事・既読・未読・お気に入り件数の集計
- 日本時間を基準とした本日の保存件数の集計
- API検索総数・成功数・失敗数の集計

## システム構成

```mermaid
flowchart LR
    A["ブラウザ<br/>HTML / CSS / JavaScript"]
    B["Flask<br/>Routes"]
    C["Service層"]
    D["SQLAlchemy<br/>Model層"]
    E[("MySQL")]
    F["Forem API"]

    A <-->|HTTP / JSON / HTML| B
    B <--> C
    C <--> D
    D <--> E
    C <-->|requests / JSON| F
```

外部APIへの通信はFlask側で行い、
ブラウザからはアプリケーションのAPIを呼び出す構成としています。

## ディレクトリ構成

```text
eba-tech-article-app/
├── app.py
├── config.py
├── extensions.py
├── requirements.txt
├── .env.example
├── migrations/
├── models/
│   ├── article.py
│   └── api_search_history.py
├── routes/
│   ├── api_routes.py
│   └── page_routes.py
├── services/
│   ├── article_service.py
│   ├── dashboard_service.py
│   ├── forem_service.py
│   └── search_history_service.py
├── templates/
│   ├── base.html
│   ├── dashboard.html
│   ├── external_articles.html
│   ├── api_search_histories.html
│   └── articles/
│       ├── list.html
│       └── detail.html
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       ├── articles.js
│       └── external_articles.js
├── utils/
│   └── url_utils.py
├── tests/
│   ├── conftest.py
│   ├── test_api_routes.py
│   ├── test_article_service.py
│   ├── test_dashboard_service.py
│   ├── test_forem_service.py
│   ├── test_page_routes.py
│   └── test_search_history_service.py
├── docs/
│   └── screenshots/
└── README.md
```

### 各レイヤーの役割

| レイヤー  | 役割                                     |
| --------- | ---------------------------------------- |
| Routes    | リクエスト受付、入力検証、レスポンス生成 |
| Services  | 業務ロジック、外部API通信、DB操作        |
| Models    | データベースのテーブル定義               |
| Templates | Jinja2によるHTML生成                     |
| Static    | CSS・JavaScriptによる表示と画面操作      |
| Utils     | 共通処理                                 |
| Tests     | 各機能の自動テスト                       |

## データベース設計

### articles

保存した技術記事を管理するテーブルです。

| カラム              | 内容                     |
| ------------------- | ------------------------ |
| id                  | 主キー                   |
| external_article_id | 外部記事ID（UNIQUE制約） |
| title               | 記事タイトル             |
| description         | 記事概要                 |
| url                 | 元記事URL                |
| author_name         | 著者名                   |
| tags                | タグ                     |
| published_at        | 公開日時                 |
| cover_image_url     | カバー画像URL            |
| is_read             | 既読状態                 |
| is_favorite         | お気に入り状態           |
| saved_at            | 保存日時                 |
| created_at          | 作成日時                 |
| updated_at          | 更新日時                 |

### api_search_histories

外部APIの検索履歴を管理するテーブルです。

| カラム        | 内容                    |
| ------------- | ----------------------- |
| id            | 主キー                  |
| query         | 検索キーワード          |
| top_days      | 検索対象日数            |
| page          | ページ番号              |
| per_page      | 1ページあたりの取得件数 |
| result_count  | 検索結果件数            |
| http_status   | HTTPステータス          |
| success       | 通信成否                |
| error_message | エラー内容              |
| searched_at   | 検索日時                |

検索履歴は記事の保存有無にかかわらず記録するため、
記事テーブルとは独立して管理しています。

## API仕様

### アプリケーションAPI

| HTTPメソッド | エンドポイント                                    | 機能               |
| ------------ | ------------------------------------------------- | ------------------ |
| GET          | /api/external-articles                            | 外部記事検索       |
| POST         | /api/external-articles/{external_article_id}/save | 外部記事保存       |
| PATCH        | /api/articles/{id}/read                           | 既読状態更新       |
| PATCH        | /api/articles/{id}/favorite                       | お気に入り状態更新 |

### 外部記事検索パラメータ

| パラメータ | 内容                            | 必須 |
| ---------- | ------------------------------- | ---- |
| q          | 検索キーワード（100文字以内）   | 必須 |
| top        | 検索対象日数                    | 任意 |
| page       | ページ番号                      | 任意 |
| per_page   | 1ページあたりの件数（最大30件） | 任意 |

### 既読状態の更新例

```http
PATCH /api/articles/1/read
Content-Type: application/json

{
    "is_read": true
}
```

### お気に入り状態の更新例

```http
PATCH /api/articles/1/favorite
Content-Type: application/json

{
    "is_favorite": true
}
```

### 外部API

Forem APIの以下のエンドポイントを利用しています。

- GET https://dev.to/api/articles/search
- GET https://dev.to/api/articles/{id}

記事の保存時には外部記事IDを使用してサーバー側で記事情報を再取得します。

## 技術的な工夫

### 1. 責務分離による保守性の向上

ルーティング、業務ロジック、データベース定義、
画面表示を分離しています。

Service層に処理を集約することで、
機能変更時の影響範囲を抑え、単体テストを行いやすくしています。

### 2. 外部API通信の例外処理

以下の異常系を考慮しています。

- 接続エラー
- タイムアウト
- HTTPエラー
- API利用制限（HTTP 429）
- JSON解析エラー
- 必須データの欠損
- 不正なデータ形式

エラー発生時には適切なレスポンスを返し、
外部記事検索の失敗内容を検索履歴に記録します。

### 3. データの整合性

- 外部記事IDによる重複チェック
- データベースのUNIQUE制約
- DB操作失敗時のロールバック
- マイグレーションによるスキーマ管理
- UTCを基準とした日時管理

アプリケーション側とデータベース側の両方で
記事の重複保存を防止しています。

### 4. 入力検証・セキュリティ

- 検索キーワードの必須・文字数チェック
- ページ番号・取得件数の範囲チェック
- 日付形式・日付範囲の検証
- 記事ID・Boolean型の検証
- 環境変数によるDB接続情報の管理
- Jinja2の自動エスケープ
- JavaScriptのtextContentによる文字列表示
- 外部URLのHTTP・HTTPSスキーム検証

外部APIから取得したデータをそのまま信頼せず、
サーバー側・クライアント側で必要な検証を行っています。

### 5. 非同期通信による操作性の向上

Fetch APIを使用し、以下の操作を画面遷移なしで行います。

- 外部記事検索
- ページ切り替え
- 記事保存
- 既読状態更新
- お気に入り状態更新

通信中のボタン無効化、処理結果の表示、
エラー時の状態復元なども実装しています。

### 6. UI・UX

- Jinja2のテンプレート継承による共通レイアウト
- CSS変数による配色・スタイル管理
- レスポンシブデザイン
- 状態に応じた色分け
- 検索結果がない場合の案内表示
- API検索履歴テーブルの横スクロール対応

## セットアップ

### 1. 必要な環境

- Python 3.14.7（動作確認済み）
- MySQL 8.4.11（動作確認済み）
- Git

### 2. 仮想環境の作成

プロジェクトのルートディレクトリで実行します。

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. ライブラリのインストール

```bash
python -m pip install -r requirements.txt
```

### 4. MySQLデータベースの作成

MySQLに管理者権限で接続し、
アプリケーション用のデータベースとユーザーを作成します。

以下は設定例です。
パスワードは自身の環境に合わせて変更してください。

```sql
CREATE DATABASE techstock
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

CREATE USER 'techstock_user'@'localhost'
    IDENTIFIED BY 'your_password';

GRANT ALL PRIVILEGES ON techstock.*
    TO 'techstock_user'@'localhost';
```

### 5. 環境変数の設定

```bash
cp .env.example .env
```

.envを自身のMySQL環境に合わせて設定します。

```dotenv
DB_USER=techstock_user
DB_PASSWORD=your_password
DB_HOST=localhost
DB_NAME=techstock
```

### 6. マイグレーションの実行

```bash
flask --app app db upgrade
```

### 7. アプリケーションの起動

```bash
flask --app app run --debug
```

ブラウザで以下のURLにアクセスします。

http://127.0.0.1:5000

※ デバッグモードはローカル開発環境専用です。

## 自動テスト

pytestを使用し、正常系・異常系の自動テストを実装しています。

### 実行方法

```bash
python -m pytest -q
```

### 実行結果

```text
126 passed
```

2026年12月15日時点で全126件のテストが成功しています。

### 主なテスト対象

| テスト対象             | 確認内容                                          |
| ---------------------- | ------------------------------------------------- |
| Forem Service          | 外部API通信、タイムアウト、HTTPエラー、データ検証 |
| Article Service        | 記事保存、重複防止、検索、状態更新                |
| Search History Service | 検索履歴の保存・取得                              |
| Dashboard Service      | 件数集計、日本時間の日付境界                      |
| API Routes             | 入力検証、正常・異常レスポンス                    |
| Page Routes            | 画面表示、日付検証、存在しない記事、URL検証       |

テストではSQLiteのインメモリデータベースと
外部API通信のモックを使用しています。

MySQLを使用したローカル環境でも、
主要機能および画面操作の手動動作確認を実施しました。

## 開発を通じて学んだこと

- Python・FlaskによるWebアプリケーション開発
- SQLAlchemyを使用したORM操作
- REST APIの設計と実装
- 外部APIとの連携および例外処理
- データベースの整合性管理
- JavaScriptによる非同期通信
- pytestによる正常系・異常系テスト
- 責務分離と共通化による保守性の向上

これまでのPHP・Laravelでの開発経験を活かしながら、
Python・FlaskにおけるWebアプリケーションの構成や
実装方法について理解を深めました。

## 今後の改善点

- ユーザー認証・ユーザーごとの記事管理
- 保存記事・検索履歴のページネーション
- MySQLを使用した統合テスト
- JavaScriptの自動テスト
- CIによる自動テストの実行
- 同時アクセス時の動作検証

本アプリケーションは学習・開発実務課題として制作したものであり、
現時点では認証機能を持たないローカル利用を前提としています。

## 外部サービス

- Forem API: https://developers.forem.com/api/v1
- DEV Community: https://dev.to/

記事情報およびカバー画像はForem APIから取得しています。
