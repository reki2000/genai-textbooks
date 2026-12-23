# やる夫のトータルリコール 図版生成記録

- 生成手段：ChatGPT built-in image generation（gpt-image-2）
- 生成日：2026-08-12
- 期待寸法：1536×1024、8-bit RGB PNG
- 配色：青 `#1f6fd0` は主信号・増強、橙 `#e07b1f` は選択・修飾、赤 `#cf3b2d` は抑制・弱化・回収・除去、灰 `#8d8d8d` は構造

## Phase 1

### 採用

1. ニューロン全体＋シナプス拡大
2. NMDA受容体からAMPA受容体までの初期LTP
3. 同じCa信号から分かれるLTPとLTD
4. シナプスから核へ届く後期LTP
5. シナプスタグと可塑性関連タンパク質の捕獲
6. Arcの局所翻訳とAMPA受容体回収
7. 扁桃体の一致入力とノルアドレナリン修飾
8. 線条体の三因子則とD1受容体経路
9. 補体を目印にしたミクログリアの刈り込み

### 再生成後に採用

- `fig7-bdnf-feedback.png`：核内転写、BDNF mRNAの核外輸送、細胞質での翻訳が分けられたことを確認して採用。分泌経路は図では模式的に省略し、本文キャプションで明記した。
- `fig10-cerebellar-ltd.png`：膜上AMPA受容体から細胞内小胞へ向かう回収矢印を確認して採用。本文は平行線維先行・適切な時間窓での登上線維活動に合わせた。

### 図にしなかった重要箇所

- ラシュリー、H.M.、LTP、薬剤投与などの実験効果：表で比較条件を読める。
- エングラムの標識・光操作：実験装置と効果説明が中心で、今回の優先度外。

### 先行図の追加

- `fig2a-nmda-gate.png` を新規生成し、2-6 節へ先出しした。
- 選定理由：静止時と脱分極時を同じ膜配置で並べ、Na流入 → 受け手の脱分極 → Mgの栓が抜ける → Ca流入という因果を一枚で追えるようにするため。
- 却下した構成：既存の `fig2-early-ltp.png` の加工・切り出し。CaM・CaMKII・AMPA受容体挿入まで含む後段の図を前倒しすると、2-6 節の問いを先に解いてしまう。
- 生成手段：ImageGen built-in。初回生成後、背景の光彩・グラデーション・影だけを除く修正を1回行った。最終プロンプトは `scripts/figs/memory-engram-prompt.txt` と `scripts/figs/memory-engram-prompt-fix-1.txt` に保存した。
- 検査：原寸と約360px幅で目視し、左のMg遮断、右のMg退出、Na/Caの流入方向、指定ラベルを確認した。下流のCaM・CaMKII・AMPA受容体挿入は描いていない。

## プロンプト

`scripts/figs/memory-engram-prompt.txt`、修正分は `scripts/figs/memory-engram-prompt-fix-1.txt`。

## 検査

| ファイル | PNG・寸法 | 原寸 | 360px | 本文整合 | 判定 |
|---|---|---|---|---|---|
| `fig1-neuron-overview.png` | pass | pass | pass | pass | 採用 |
| `fig2-early-ltp.png` | pass | pass | pass | pass | 採用 |
| `fig3-ltp-ltd-branch.png` | pass | pass | pass | pass | 採用 |
| `fig4-late-ltp-nucleus.png` | pass | pass | pass | pass | 採用 |
| `fig5-synaptic-tagging.png` | pass | pass | pass | pass | 採用 |
| `fig6-local-translation-arc.png` | pass | pass | pass | pass | 採用 |
| `fig7-bdnf-feedback.png` | pass | pass | pass | pass | 採用（再生成） |
| `fig8-amygdala-circuit.png` | pass | pass | pass | pass | 採用 |
| `fig9-striatum-three-factor.png` | pass | pass | pass | pass | 採用 |
| `fig10-cerebellar-ltd.png` | pass | pass | pass | pass | 採用（再生成） |
| `fig11-complement-pruning.png` | pass | pass | pass | pass | 採用 |
