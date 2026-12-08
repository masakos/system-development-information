# system-development-information

システム開発・データベース・ネットワークの授業資料です。

公開サイト: <https://masakos.github.io/system-development-information/>

## システム開発

- [システム開発の工程](system-development/docs/01_system-dev.md)
- [コード設計](system-development/docs/02_code_design.md)
- [モジュールとは](system-development/docs/03_module.md)
- [テスト](system-development/docs/04_test.html)
- [確認問題（モジュール設計・コード設計）](system-development/work/001.md)
- [確認問題（ホワイトボックステスト）](system-development/work/002.html)

## データベース

- [データベースとは](dbms/docs/01_about_dbms.md)
- [データベース設計（ER図）](dbms/docs/03_er_diagram.md)
- [正規化](dbms/docs/05_normalization.md)
- [トランザクションと排他制御](dbms/docs/06_transaction.md)
- [SQL演習 第1回 SELECT文の基本](dbms/lesson/lesson1_select.md)
- [TODOアプリで学ぶデータベース設計](dbms/todoApp/README.md)

## ネットワーク

- [第1回 ネットワークのしくみ](network/lesson01.html)
- [第2回 OSI参照モデルとLAN間接続装置](network/lesson02.html)
- [第3回 IPアドレスをくわしく](network/lesson03.html)

---

## サイトの作り方（先生向け）

資料（`.md` / `.java` / `.sql` / `.html` など）はそのまま置くだけで、`main` に push すると GitHub Actions が自動で GitHub Pages に公開します。`.md` は HTML のページに、`.java` / `.sql` などは色付きでコードを表示するページに変換され、`.html` は変換せずそのまま公開されます。

- メニューに新しい資料を出したいときは `mkdocs.yml` の `nav:` に 1 行追加します（`.html` はファイル名をそのまま書きます。例: `network/lesson04.html`。`.java` / `.sql` は、ファイル名の後ろに `.md` を付けて書きます。例: `dbms/sql/00_create_and_seed.sql.md`）。
- 手元で確認するとき:

```sh
pip install -r requirements.txt
python tools/build_site.py
mkdocs serve        # http://127.0.0.1:8000 で確認
```
