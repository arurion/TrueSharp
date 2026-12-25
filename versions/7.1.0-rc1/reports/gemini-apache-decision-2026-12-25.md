# GeminiによるApache-2.0遡及適用の決定（2026-12-25）

## 経緯

- 本人が「Apache遡及もGeminiに決めさせて」と指示し、決定をGeminiに委任した。
- 材料は `docs/beta2-decisions.md` §2 の選択肢A全遡及／B遡及なし／C範囲限定と影響、共通確認事項、判断材料としての問いをそのまま渡した。背景として、7.1.0-beta1公開時のApache-2.0採用（Copyright 2026 arurion）、rc64凍結版と過去版アーカイブへの遡及が未決定でNOTICE/READMEに明記してあること、生成・改変フォントの権利は利用者側でライセンス対象外であること、beta2区切りと保守モード移行の文脈、権利者の方針（GAにしない、主張は証拠範囲内、ライセンス判断は裏取りしてから）を伝えた。ローカルパス・個人情報は含めていない。
- モデル: `gemini-4-hydrogen` は HTTP 503 UNAVAILABLE のため、規定の振替で `gemini-3.8-flash` へ1回振り替えて取得した（指定と違うモデルでの代行）。usage: prompt 1,580 / candidates 1,663 / thoughts 1,059 / total 4,302 tokens。
- 本書は決定の記録であり、確定の反映（NOTICE/README等の文面更新）は次弾で行う。コード修正・pushはしていない。

## 決定の要約

**選択肢B: 遡及しない。** TrueSharp 7.1.0-rc1（7.1.0-beta1）以降のみApache-2.0対象とし、7.0.0-rc64凍結版と過去版アーカイブ（TypeHint 1.0〜rc63）には遡及適用しない。

理由は、保守モード移行局面での管理コスト最小化と解釈の揺らぎ排除、凍結ZIP内部表示と外部宣言の一致、7.1系で必須用途3つが実現可能で利用者利益が損なわれないこと。Aは第三者素材の棚卸し未了のまま後から狭められない許諾を全域に広げる点、Cは境界対応表の維持コストが保守モードに逆行する点で不採用。

## 反映時の注意（こちら側の補足）

- Gemini文面案中の日付 `2026-03-30` は例示であり、実際の確定日（2026-12-25）に置き換えること。
- NOTICEを正本とし、README等は要約＋参照に留める提案。凍結ZIP・過去版タグには触れない。
- beta1以降の作業用draft群は「7.1.0-rc1 and later」に含まれる扱い。

---

## Gemini応答全文

外部アドバイザーとしての判断を以下のとおり決定します。

---

# 1. 決定

**選択肢 B: 遡及しない（現行境界を維持し、過去版は Apache-2.0 の対象外と確定する）**

TrueSharp 7.1.0-rc1（7.1.0-beta1）以降のみを Apache-2.0 の適用対象とし、7.0.0-rc64 凍結版およびそれ以前の過去版アーカイブ（TypeHint 1.0 〜 rc63）には Apache-2.0 を遡及適用しません。

---

# 2. 理由

1. **プロジェクト基本方針（「主張は証拠範囲内に置く」「保守モード移行」）との合致**
   現在プロジェクトは 7.1.0-beta2 をもって保守モードへ移行する段階にあります。この局面で最も重視すべきは「管理コストの最小化」と「解釈の揺らぎの排除」です。過去資産に対してライセンスを遡及させる場合、過去版に含まれるテスト用フォントや引用コードなどの第三者権利関係の完全な裏取りが必要になりますが、保守入りを目前にした段階でその棚卸しコストを背負うのは合理的ではありません。

2. **凍結ZIPの完全性の保護**
   rc64 はハッシュ固定で凍結されており、アーカイブ内部のライセンス表示を改変できません。「ZIP内部の表示」と「外部の遡及宣言」が食い違う状態は、将来にわたって外部利用者への説明責任（摩擦）を生み続けます。遡及しないことで、凍結成果物の状態と外部の権利主張が完全に一致します。

3. **利用実態における十分性**
   すでに 7.1 系（beta1 / beta2）が Apache-2.0 の下で実用ベータとして提供されています。チューリング完全性、ヒンティング作業、フォント改造という3大用途はいずれも 7.1 系で実現可能であり、あえて旧版（rc64以前）をオープンライセンス化しなくても利用者の利益は損なわれません。

### 他の選択肢を採らない理由
- **選択肢 A を採らない理由:** 過去版全体に潜在する第三者素材（テストフォント等）の棚卸しが完了しておらず、後から権利範囲を狭められない Apache-2.0 を安易に全域適用することは「証拠範囲内に置く」方針に反し、法的な不確実性を残すため。
- **選択肢 C を採らない理由:** 「仕様のみ」「rc64のみ」といった限定遡及は、版×対象（コード／仕様／成果物）の境界対応表を長期的に維持・説明し続けるコストが発生し、保守モードの理念に逆行するため。

---

# 3. 確定時に書くべき文面案

日付は確定日（例として `2026-03-30`）を記載する想定です。実際の反映日に置き換えてください。

### NOTICE（正本）

#### 英語版
```text
TrueSharp
Copyright 2026 arurion

This product includes software developed by arurion.

[Licensing Scope Decision: As of March 30, 2026]
- TrueSharp 7.1.0-rc1 (including 7.1.0-beta1) and later versions are licensed under the Apache License, Version 2.0.
- Pre-7.1 versions, including the frozen 7.0.0-rc64 specification/kits and historical archives (TypeHint 1.0 through rc63), are NOT licensed under Apache-2.0. No retroactive license is granted for these prior versions.
- All fonts generated, modified, or hinted using TrueSharp belong entirely to their respective creators or rights holders and are expressly excluded from the scope of this license.
```

#### 日本語版（参考訳または二言語併記用）
```text
TrueSharp
Copyright 2026 arurion

本製品は arurion によって開発されたソフトウェアを含みます。

[ライセンス適用範囲の確定: 2026年3月30日策定]
- TrueSharp 7.1.0-rc1（7.1.0-beta1 を含む）以降のバージョンに Apache License, Version 2.0 が適用されます。
- 凍結版 7.0.0-rc64（仕様およびキット）ならびに過去版アーカイブ（TypeHint 1.0 〜 rc63）を含む 7.1 未満の旧バージョンには Apache-2.0 は遡及適用されません。
- TrueSharp を用いて生成、改造、またはヒンティング処理されたすべてのフォントの権利は各作成者・権利者に帰属し、本ライセンスの適用対象外です。
```

---

### README（要約・リンク）

#### 英語版
```markdown
## License

TrueSharp 7.1.0-rc1 and later versions are released under the [Apache License, Version 2.0](LICENSE).

- **Retroactive Scope:** As confirmed on March 30, 2026, previous versions (7.0.0-rc64 frozen release and past archives prior to 7.1) are **not** licensed under Apache-2.0.
- **Output Fonts Excluded:** All fonts generated, modified, or processed by TrueSharp belong to their respective creators and are completely exempt from this project's license.

For detailed terms, see the [NOTICE](NOTICE) file.
```

#### 日本語版
```markdown
## ライセンス

TrueSharp 7.1.0-rc1 以降のバージョンは [Apache License, Version 2.0](LICENSE) の下で公開されています。

- **遡及適用の範囲:** 2026年3月30日の決定に基づき、旧バージョン（7.0.0-rc64 凍結版および 7.1 未満の過去版アーカイブ）には Apache-2.0 は**適用されません**。
- **出力フォントの除外:** TrueSharp によって生成・改造・処理されたフォントの権利は利用者に帰属し、本ライセンスの対象外です。

詳細は [NOTICE](NOTICE) ファイルを参照してください。
```

---

# 4. 反映時の注意点

1. **NOTICE を「唯一の真実（SSoT）」にする**
   日付・対象版・除外条項を網羅した正式な宣言はルートの `NOTICE` に置き、`README.md` や `pyproject.toml`、各リリースノートからは「詳細は NOTICE を参照」とリンクを貼る形に留めてください。複数箇所に異なる粒度で記述すると将来の文面齟齬の原因になります。
2. **凍結ZIPおよび過去版タグには一切触れない**
   `7.0.0-rc64` の ZIP ファイルや過去のリリースタグ／コミットはハッシュ不変性を担保するため改変せず、現行リポジトリの最新ブランチ（7.1系）のドキュメント更新のみで確定を明示してください。
3. **作業用ドラフト（beta1〜beta2）の位置づけ**
   beta1 以降の作業用ドラフト群は「7.1.0-rc1 and later」に含まれるため、特に追加の断り書きを入れずとも自動的に Apache-2.0 適用下として扱われます。
