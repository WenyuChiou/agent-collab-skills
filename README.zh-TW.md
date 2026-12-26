# Agent Collab Skills

> [English](README.md) · [公開 harness 合約](docs/public-harness-contract.md) · [Native lanes 對應說明](docs/native-lanes.md) · [0.6 遷移指南](docs/migration-0.6.md) · [0.5 遷移指南](docs/migration-0.5.md) · [0.4 遷移指南](docs/migration-0.4.md)

本文件使用繁體中文。

一組與供應商無關的**多 agent 協作技能**，搭配純標準庫優先的 Python harness（`agent-collab-harness`），用於有明確邊界、可恢復、且關鍵步驟由人類授權的 agent 工作流。

它不取代你的宿主環境（Claude Code 或 Antigravity IDE），而是補上可移植的分工角色、context 上限、對立審查、驗收關卡與可稽核的 checkpoint。

## 架構

```mermaid
flowchart LR
    H[人類決策者] --> P[Primary agent]
    P --> S[任務拆分]
    S --> E[Delegated executor]
    S --> R[Reviewer]
    E --> C[Task checkpoint]
    R --> C
    C --> Y[Canonical policy 評估]
    Y -->|continue| S
    Y -->|checkpoint| P
    Y -->|stop| Q{停止 scope}
    Q -->|action| X[診斷或等待]
    Q -->|goal| B[明確 blocker]
    E --> O[Acceptance gate：結果對帳]
    R --> O
    O --> A[Acceptance evidence]
    A --> H
    H -->|approve / decline / revise| D[Append-only 人類決策]
```

## Skills

每個 skill 依具體協作情境自動觸發：

| Skill | 使用時機 | 職責 |
|---|---|---|
| `agent-task-splitter` | 即將針對同一目標啟動 2 個以上 subagent、workflow lane 或 delegate | 啟動前先定義一張 lane 表：角色、model 等級、互不重疊的可寫路徑、有界任務書與合併驗收步驟。 |
| `agent-context-budget` | 啟動平行／背景通道，或輸出／handoff 超過簡短摘要 | 限制回傳大小（摘要內嵌、細節給路徑）、遵循宿主路由與明確指定的模型選擇，將重要決策寫為 proposal。 |
| `agent-debate` | 重大決策有兩個都合理的選項 | 由兩位立場對立的 reviewer 檢視相同證據並訂明回合上限；綜合結論交給人類裁決，不以投票決定事實。 |
| `agent-acceptance-gate` | 彙整獨立審查或委派結果，或準備 commit／push 多語文件、catalog 或前沿模型宣稱 | 先說明 PASS／CONDITIONAL PASS／FAIL、關鍵證據與未解問題。審查紀錄保留失敗情形與完整檢查結果。 |

委派前先確認每位接收者獲准存取哪些資料。缺少必要審查時，相關主張無法通過驗收。若只缺少選配審查，最多只能給 CONDITIONAL PASS。

轉址 stub（將於 `0.7.0` 移除，見 [0.6 遷移指南](docs/migration-0.6.md)）：
`agent-output-reconciler` → `agent-acceptance-gate`；`agent-shared-memory` → `agent-context-budget`；`agent-plan-act-reflect` → 已併入 `agent-context-budget`。

## 快速安裝

```bash
claude plugin marketplace add WenyuChiou/agent-collab-skills
claude plugin install agent-collab-workspace@agent-collab-skills
```

也可使用 `scripts/install-all.sh` 或 `scripts/install-all.ps1`。可選搭配 [`aim-higher`](https://github.com/WenyuChiou/aim-higher)（`claude plugin install aim-higher@agent-collab-skills`）事先寫入目標基準。

## Native mode 與 harness mode

- **Native mode（預設）：** 當所有通道都在同一個互動工作階段內執行（Claude Code `Agent` / `Worktree`，或 Antigravity IDE `/swarm` / `invoke_subagent`），分工表與任務書直接在對話中運作，不寫入 `.coord/`。詳見 [Native lanes 對應說明](docs/native-lanes.md)（含 repo 根目錄與 `/swarm` 隔離規則）。
- **Harness mode：** 當任務跨 session／跨工具（`codex-delegate`、`antigravity-delegate`）、無人看管執行、中斷後須恢復，或設定了 `AGENT_COLLAB_POLICY` 時啟用（policy 無法讀取一律 fail closed）。

## 公開 harness package

套件：`agent-collab-harness` · 匯入：`agent_collab_harness` · 指令：`agent-collab`

```bash
python -m pip install agent-collab-harness
agent-collab policy validate --policy "$AGENT_COLLAB_POLICY" --json
agent-collab checkpoint validate --checkpoint .coord/checkpoint.json --json
agent-collab policy evaluate --policy "$AGENT_COLLAB_POLICY" --checkpoint .coord/checkpoint.json --json
agent-collab doctor --json
```

<details>
<summary>進階：v2 goal slices、checkpoint 遷移與 HMAC 人類授權細節</summary>

```bash
agent-collab checkpoint migrate \
  --checkpoint .coord/checkpoint-v1.json \
  --policy .coord/policy-v2.json \
  --metadata .coord/migration-request.json \
  --output .coord/checkpoint-v2.json
agent-collab checkpoint advance \
  --checkpoint .coord/checkpoint-v2.json \
  --policy .coord/policy-v2.json \
  --request-id stable-transition-id \
  --expected-sha256 RAW_FILE_SHA256
```

- **純標準庫執行期：** 採嚴格 JSON policy（`.yaml` 僅在內容本身為有效 JSON 時接受），設定存在但無法讀取一律 fail closed。
- **Budget 來源：** 由 `AGENT_COLLAB_POLICY` 指定單一來源（亦支援 `${CODEX_HOME}/portable-harness/policies/agent-budget.yaml`）。
- **HMAC 綁定人類決策：** 透過 `AGENT_COLLAB_HUMAN_KEYS_JSON` 與 `human_authorization.key_hashes` 驗證（未簽章修改與無明確信任根的舊版 portable v1 一律 fail closed）。詳見 [0.5 遷移指南](docs/migration-0.5.md)。

</details>

## 角色合約

計畫固定使用四個公開角色，模型與供應商選擇交給宿主 adapter 決定，不在執行期間靜默切換：

- `primary-agent`：負責計畫、checkpoint 與人類決策交接。
- `delegated-executor`：於不重疊的可寫路徑內執行有界任務。
- `reviewer`：獨立驗證證據、diff 與風險。
- `synthesizer`：整理已完成結果，不捏造缺失產出。

## Scratch、證據與 memory

`.coord/` 與 `.ai/` 預設為 gitignored 暫存目錄，僅可明確提升恢復用 checkpoint、交付產物或不可變驗收證據。Memory 一律為 proposal-only，任何套用、取代或刪除 canonical append-only 紀錄都必須經過已記錄的人類決策。

## 開發

```bash
python -m pip install -e .
python -m pytest -q
python scripts/check_skill_contracts.py
agent-collab doctor --json
```

合約與發版規範見 [CONTRIBUTING.md](CONTRIBUTING.md)。
