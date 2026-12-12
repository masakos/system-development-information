# system-development-information

システム開発・データベース・ネットワークの授業資料です。

公開サイト: <https://masakos.github.io/system-development-information/>

## システム開発

- [システム開発の工程](system-development/01_system_development.md)
- [コード設計](system-development/02_code_design.md)
- [モジュールとは](system-development/03_module.md)
- [テスト](system-development/04_test.html)
- [確認問題（モジュール設計・コード設計）](system-development/exercises/01_module_code_design.md)
- [確認問題（ホワイトボックステスト）](system-development/exercises/02_whitebox_test.html)

## データベース

- [データベースとは](database/02_about_database.md)
- [データベース設計（ER図）](database/04_er_diagram.md)
- [正規化](database/07_normalization.md)
- [トランザクションと排他制御](database/10_transaction.md)
- [SQL演習 第1回 SELECT文の基本](database/sql/01_select.md)
- [TODOアプリで学ぶデータベース設計](database/todo-app/README.md)

## ネットワーク

- [第1回 ネットワークのしくみ](network/01_network_basics.html)
- [第2回 OSI参照モデルとLAN間接続装置](network/02_osi_and_lan.html)
- [第3回 IPアドレスをくわしく](network/03_ip_address.html)
- [第4回 Webページが届くまでとトラブルの切り分け](network/04_web_access_troubleshooting.html)

---

## フォルダ構成

```
system-development/   システム開発
database/             データベース
network/              ネットワーク
tools/                サイトを作るためのスクリプト
```


## サイトの作り方

資料（`.md` / `.java` / `.sql` / `.html` など）はそのまま置くだけで、`main` に push すると GitHub Actions が自動で GitHub Pages に公開します。`.md` は HTML のページに、`.java` / `.sql` などは色付きでコードを表示するページに変換され、`.html` は変換せずそのまま公開されます。

- メニューに新しい資料を出したいときは `mkdocs.yml` の `nav:` に 1 行追加します（`.html` はファイル名をそのまま書きます。例: `network/04_routing.html`。`.java` / `.sql` は、ファイル名の後ろに `.md` を付けて書きます。例: `database/sql/00_create_and_seed.sql.md`）。
- 手元で確認するとき:

```sh
pip install -r requirements.txt
python tools/build_site.py
mkdocs serve        # http://127.0.0.1:8000 で確認
```
