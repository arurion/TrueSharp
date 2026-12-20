# コンパイラ第三十六弾 系統A 報告（2026-12-20）

K05残FAIL縮小。候補から「入口loop/入口丸め依存
単独ブロック」を選び、生成経路ごとに分けて是正した。
GA・凍結・完了宣言ではない。UNINTEGRATED 3件ほか
既知残FAILは未解消（FAIL表示を維持）。rc64凍結ZIP
SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を照合した。`ga-lean/` と生成表には触れて
いない。ZIP・push・統合回帰・STATUS/README追随は
統合側に残す。

## 選定と実測で判明した事実

- 仕様5.2は各実行単位（prep/各グリフ/fpgm関数）の
  初期状態として `loop=1`、`ZP0=ZP1=ZP2=1`、
  `round_state=RTG` 等を規定し、RestoreDefaultGS
  挿入で物理保証するとしている。従来 fullpath の
  第一asmブロック入口は loop/ZP=INIT を無条件に
  仮定しながら丸めだけ未知で、呼出なし単独
  ODD/EVEN均衡形が TH115 だった（compiler37で
  「呼出前RTG証明」まで進んだが入口自体は仮定
  しなかった）。
- 生成列を全数確認した結果、コンパイラ生成コードは
  RestoreDefaultGS（RTG再発行）以外に丸めsetterを
  出さない。幾何Phase1/2も丸めsetter・SZPを出さず、
  SLOOPバッチは消費される。
- Modify経路には入口保証が崩れる経路と、解析前提と
  生成の食い違い（安全側でない既存受理）が実測で
  見つかった。
  - Modify生成では直接asm関数の入口/出口
    RestoreDefaultGS が出ていなかった（生成fpgm
    バイトに GS_INIT なしを実測）。そのため呼出先が
    ROFF/SLOOP2を残す関数を呼んだ後のODD/SHP1
    均衡形が Modify で受理されていた。fullpath解析は
    出口復元前提だった（仕様5.5.3節8項は入口/出口
    復元を規定する）。
  - Modify生成では prep直接asmの末尾
    RestoreDefaultGS も出ていなかった（prep replace
    で prep=`7a`（ROFF）のみを実測。仕様5.5.4節）。
  - Modify で prep=keep＋glyph_instr=replace の
    場合、保持された既存prepの出口GSが証明できない
    のに、第一ブロック loop/ZP=INIT仮定で単独SHP1が
    受理されていた。既存prepが loop=2 を残せば
    実行時リークする。
  - prep=keep-append でも True# prep生成分が空だと
    GS_INIT が出ない。この場合も glyph replace 入口は
    証明できない。

## 是正内容

- `kit/patched/fullpath.py`: `Compiler` に
  `entry_states`（文脈 glyph/prep/fn → 入口INIT証明
  可否）を追加。既定は Standalone 全文脈証明可、
  Modify 未指定は fn のみ証明可（保守側）。
  `_ASM_STATE_INIT` の丸め成分を RTG とし、第一
  ブロック入口は文脈入口状態から開始する。入口
  証明済みなら loop/ZP はINIT固定、丸めはギャップ
  遷移の証明成分（return後等到達不能・未モデルでは
  未知のままTH115維持）。入口未証明ならギャップ
  状態全体を持ち越す（Shift前置でloop/ZPのみ証明、
  直接asm呼出で全リセット証明、条件付き呼出は未知
  と合流）。
- `modify/source.py`: コンポーネントモードとソース
  から入口証明を導出して渡す。fn は常時証明可
  （生成FDEF入口復元）。prep は replace（VM初期GS）/
  keep-append（GS_INIT）で証明可、keep は不可。
  glyph は keep-append（GS_INIT）、または replace
  かつ（prep replace、または prep keep-append かつ
  生成prep非空）で証明可。生成prep非空は字句走査で
  保守判定し、証明できなければ未証明側に倒す。
  あわせてソース直接asm関数へ `asm_restore`、
  prep/compute直接asmへ `prep_asm_restore` を立てる。
- `modify/generate.py`: `asm_restore` 関数の引数格納後
  入口と共有 `__ret__` 出口へ、`prep_asm_restore`
  の prep 末尾（shadow保存後）へ RestoreDefaultGS
  （42バイト）を挿入する。深度中立（+1ピーク）。
  直接 Program API の raw 関数/prep は出力指定
  そのもの（呼出側GSを使う場合がある）なので復元を
  足さず従来バイトのまま。これにより compiler23〜32
  等の payload ハッシュピンは不変だった。
- tsc raw列側（MayLeakAsm導出）は入口復元のない生成
  経路と共有されるため入口未知のまま残した（安全側、
  単独rawは残FAIL）。storage_plan複写も同様。

## 分類変化（実測）

- Standalone: glyph/prep/fn 単独ODD・EVEN均衡形、
  Shiftのみ、条件付き/短絡右辺/ループ内呼出後、
  when後、別グリフ、prep ROFF後glyph、呼出先ROFF
  でも出口RTG、が受理化。return後、ROFF/SROUND
  上書き、RTG同点、while内ODD後ROFFは TH115 維持。
- Modify既定（keep-append）: glyph/prep/fn単独ODD・
  SHP1、ROFF関数呼出後ODD、prep ROFF後glyph ODD
  が受理（生成復元是正を含む）。
- 安全側でない既存受理の是正（新規TH115）:
  prep=keep＋glyph replace の単独ODD/SHP1、
  glyph replace のみ（生成prep空でGS_INITなし）の
  単独ODD/SHP1。いずれも保持既存prep出口が証明
  できないためで、Shift前置（SHP1のみ）・直接asm
  呼出前置・ソースprep宣言・prep replace で証明
  できる形は受理する。誤拒否を増やさない範囲として
  証明可能な代替形をテストで固定した。

## 生成バイト

- 分類不変形はハッシュ一致: Standalone単独SHP1
  `a3b67c187929913b`、RTGブロック後ODD
  `41a41b935054fbc0`、Modify既定 glyph SHP1命令列
  `14576c5a52f22671`（131バイト）。compiler37の
  ハッシュピン8件も不変。
- 変化は受理化そのもの（単独ODD `05ce03fc56a0bc1f`、
  prep単独ODD `68d4dd14f2ac74b5`、fn単独ODD
  `a58d196f6648b121`）と、Modifyソース直接asm関数
  入口/出口・prep末尾への復元列42バイト挿入のみ。
  prep replace + ROFF は `7a` + GS_INIT（43バイト）、
  直接asm関数の生成fpgmには GS_INIT が入口/出口の
  2回含まれることをテストで固定した。

## テスト

- 新規 `modify/test_compiler38_k05.py` 46/46 PASS。
- 旧期待追随（理由コメント付き）:
  `test_compiler37_k05.py`（入口証明で受理化した
  14形とModify既定2形）、`test_compiler36_k05.py`
  （入口ODD_when後を受理側へ）、
  `test_compiler31_k05.py`（setter無しODDを受理化）。
  payloadハッシュピンの追随は不要だった（直接API
  rawに復元を足さないため）。
- K05関連回帰を逐次実行し全てexit 0（分母は各
  スイート単独、合算しない）: compiler38 46/46、
  37 56/56、36 44/44、35 52/52、34 44/44、33 56/56、
  32 56/56、31 65/65、30 52/52、29 60/60、28 42/42、
  27 23/23、26 26/26、25 30/30、23 33/33、22 30/30、
  21 34/34、20 35/35、18 41/41、17 32/32、13 45/45、
  12 40/40、11 41/41、10 39/39、8_k04k05 41/41、
  gs_errata fails=0、round8_fullpath_modify_entry
  27/27、k05_modify_api 110/110（UNINTEGRATED 3件の
  FAIL表示は維持）。受け入れ31件は統合側で確認する
  （他スイートと合算しない）。

## 仕様・文書

- 仕様は変更履歴37追記のみ、条項新設なし、MUST行
  300・出現423不変を実測。編集後仕様SHA-256
  `92c320a719b9c257ffb9282fd7fedcce8bcf6325b3b97faa679fb839d239fa37`。
- `modify/modify-profile.md` の compiler37 文の後に
  compiler38 追随文を追加。

## 変更ファイル

- `kit/patched/fullpath.py`
- `modify/source.py`
- `modify/generate.py`
- `modify/test_compiler38_k05.py`（新規）
- `modify/test_compiler37_k05.py`（旧期待追随）
- `modify/test_compiler36_k05.py`（旧期待追随）
- `modify/test_compiler31_k05.py`（旧期待追随）
- `spec/truesharp-spec-7.1.0-rc1-draft.md`（変更履歴37）
- `modify/modify-profile.md`（追随文）
- `reports/compiler38-residual.md`（本報告）

## 残FAIL

- 入口に依存する単独raw（tsc入口未知）、入口未証明
  経路（保持prep上のglyph等）の単独ブロック、
  SROUND下/同点ODD・EVEN、ROUND/NROUND由来個数、
  非exact MUL/DIV、証明不能推移呼出may合流、
  到達不能入れ子ブロック入口証明、動的点番号
  Zone0計上、tz_*、注釈なし素通り、型証明不能
  WS[]、保持上限超過。
- ModifyグリフPhase3末尾復元も生成に無いことを
  実測した（glyph replace asm後 `7a 00 01 30 31`、
  GS_INITなし）。when/stabへの影響であり入口証明
  （prep出口連鎖）には依存しないため本弾では触らず
  残FAILとして残す。
- UNINTEGRATED 3件はFAIL維持。GA・凍結・完了宣言
  なし。rc64凍結版は不変。
