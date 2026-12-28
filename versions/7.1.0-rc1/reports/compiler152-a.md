# compiler152 系統A 実使用検証（第百五十弾・保守モード）

beta2保守モード。能動的FAIL掘り（K08感度・敵対的
オブジェクト上書き）は行っていない。必須3用途を
compiler130〜151とは別の実例で実行した。意味論バグは
踏まず、修正は全て `diag_catalog.py` の診断表示・
具体策のみ（意味論・受理範囲・診断コード・終了コード
不変）。版番号は上げていない。GA宣言なし。

## 実使用3用途

1. チューリング完全で遊ぶ: RSA玩具例（p=61、q=53、
   n=3233、e=17、d=2753。冪剰余を fpgm 内 fn の
   二乗・乗算ループで書き、m=65→c=2790→m=65、
   n=61×53、(17×2753)%3120=1、cの上位/下位
   10/230 を Python 組み込み `pow()` で独立照合）。
   輪郭は Liberation Serif Italic の P（2輪郭）を
   借用し、cの上位バイトで変位。生成グリフは
   .notdef/P/space、P の命令114バイト。この書体は
   compiler134 でヒンティング対象として登場済みで、
   新規なのは実例とグリフである（正直に明記する）。
   int は符号付き32ビットなので、積が収まる小さい
   法でだけ書ける点も診断文面に明記した。
2. ヒンティングを楽にする: Noto Sans Phoenician
   Regular（UPEM 1000、34グリフ、fpgmなし）の
   𐤀 𐤁 𐤂 𐤃（輪郭2/2/1/2、命令は当初空）。
   𐤀 にステムトークン 80.funits
   （VerticalPair.Leftmost.Width。Contour[0] の
   左辺 AlignToGrid 併記は TH068 競合となるため
   外した）、𐤁 に ppem帯（9..13 / 14..24）。
   Modify keep-append で4文字の命令が 80/175/55/61
   バイト、CVTは無し→[80] になることを実測した。
3. 既存フォント改造: Noto Sans Tifinagh Regular
   （UPEM 1000、164グリフ）の ⴰ（uni2D30、命令
   43→104バイト）と ⴱ（uni2D31、62→129バイト）を
   keep-append。グリフ数と fpgm長（3,596バイト）は
   不変であることを実測した。

実フォント3件はいずれも `fc-list` で実在確認した
（Liberation Serif Italic、Noto Sans Phoenician、
Noto Sans Tifinagh）。

正常入力の生成バイトは編集前ベースラインとSHA-256一致:

- RSA: `b4284ac21a8d5ed66e17bbe6871b26ed633749e649f02182479da5957441f5b2`
- フェニキア文字: `11d898143f8956d9b41b7631700c95fd60cd09ebf7687271c8ac53e4f17c8312`
- Modify: `606624850f37176b7aa120cd2d865b94d4e204a87f484cd15810ed510a9a10c9`

## 踏んだ摩擦と修正（diag_catalog.py のみ）

- TH001: `rsa k;` / `prime p;` / `keypair k;` /
  `bigint x;` / `bignum`・`modulus`・`ciphertext`・
  `plaintext`・`public_key`・`private_key`・`key`
  宣言が素だった。RSA・鍵・多倍長整数型自体が無く、
  素数・法・指数・平文・暗号文は int 定数／変数、
  冪剰余は fpgm 内 fn の二乗・乗算ループである旨と、
  int が符号付き32ビットで積の収まる小さい法でだけ
  書ける旨を案内。`var x: rsa` / `bigint`
  （int へ誤誘導）/ `keypair` 等（TH051）も同様に
  案内。
- TH057: `rsa(1)` / `encrypt(1)` / `decrypt(1)` /
  `modpow(1)` / `powmod(1)` / `mod_inverse(1)` /
  `inverse_mod`・`keygen`・`generate_key`・
  `is_prime`・`prime` が素だった（`pow` / `gcd` は
  説明済み）。冪剰余は fpgm 内 fn で暗号化・復号とも
  同じ fn を指数で呼び分ける形、法逆元は拡張
  ユークリッド互除法、鍵生成・素数判定は int 定数と
  試し割りである旨を案内。
- TH059: `stats.ciphertext` / `.plaintext` /
  `.modulus` / `.exponent` / `.key` / `.prime`
  （`.public`・`.private`・`.cipher`・`.message` も）
  が素だった。RSA・鍵・レコード型は無く、平文・
  暗号文・法・指数・鍵は int 変数か tape 要素、
  冪剰余は fpgm 内 fn である旨を案内（入口の
  正規表現の選択肢へも新フィールド名を追加）。
- TH004: `Alf`/`Bet`/`Gaml`/`Delt`/`Phoenician`/
  `Ox`/`House`/`Camel`/`Door` と `Ya`/`Yab`/`Yag`/
  `Yad`/`Yaz`/`Tifinagh`/`Triangle`/`Amazigh` が
  raw_pt 案内へ落ちていた（`Circle`/`Dot` は説明
  済み）。フェニキア文字・ティフィナグ文字は文字名
  では選べず字形は輪郭の集まりである旨を案内。
  一般名（Bet/Ox/House/Camel/Door、Ya/Triangle/
  Amazigh）は同行にその文字体系のグリフがある場合
  だけに限定した（Bet はヘブライ文字名でもあるため
  無条件には主張しない）。
- TH071: `alf`/`gaml`/`delt`/`phoenician-alf`/
  `phoenician-bet`/`phoenician-gaml`/
  `phoenician-delt` と `ya`/`yab`/`yag`/`yad`/
  `yaz`/`tifinagh-ya`/`tifinagh-yaz` の別名解決を
  追加。裸の `bet` はヘブライ文字名と衝突するため
  意図的に入れていない。post名 `u10900`（Noto Sans
  Phoenician）と `uni2D30`/`uni2D31`（Noto Sans
  Tifinagh）がそのまま解決することは実測済み。

## テスト

- 新規 `test_compiler152_realuse_a.py`: **68/68 PASS**
  （実フォント3件、RSA独立照合、実使用3用途と
  バイト不変、post名の解決、診断53件）。
- 回帰確認: `test_compiler151_realuse_a.py` 53/53 PASS。

## 残り・申し送り

- 実バグ（意味論）は踏んでいない。仕様判断・受理範囲
  変更が要る申し送りは新たに発生していない。
- 未検証: 生成フォントの実ラスタライザ描画、RSA の
  prep/fpgm バイトコードを実インタプリタで実行した
  結果（独立Python照合と生成バイト不変まで）。
  TH071 のフェニキア文字 post名は Noto Sans
  Phoenician、ティフィナグ文字 post名は Noto Sans
  Tifinagh で実測した形で、他フォントでは post名が
  異なることがある。実サイズの RSA（多倍長）は
  int の範囲外で未検証・対象外である。
- 編集は `diag_catalog.py`（自分の追加箇所のみ）、
  新規テスト、本報告のみ。他系統ファイルには
  触っていない。統合回帰全体・ZIP・pushは統合担当に
  委ねる。
