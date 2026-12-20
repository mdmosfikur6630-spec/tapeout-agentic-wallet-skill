# tapeout-agentic-wallet

An installable **AI-agent skill** that lets any agent (Claude Code, Codex,
Cursor, OpenClaw/Hermes-style agents that read `SKILL.md`) access the
**TapeOut** ecosystem using a **Binance Agentic Wallet** (`baw` CLI) as the
signer.

Read-first, approval-gated: the skill can inspect everything on-chain, but it
never moves value without the user explicitly approving the exact action after
a full preview.

## What it does

- **Reads** the TapeOut ecosystem on BSC mainnet: `$BEM` balances, token
  supply, DEX pair reserves, circuit ownership (`ownerOf`).
- **Previews** any write action (mint shares, buy/sell `$BEM`, run a circuit,
  send a TapeSend message, approvals, NFT transfers) as a human-readable
  summary with a hard approval gate.
- **Documents** the Binance Agentic Wallet model and its hard limits (no key
  export, no raw-tx mode, no gas-price option, session expiry, in-app approval).
- **Guides** safe interaction with TapeOut products: Proof of Design, circuits
  as NFTs, ERC-6551 containers, DeWEB `.tape` sites, `$BEM`, TapeSend,
  TapeRelay, TapeCode, TapeAI.

## Install

### Option A — `npx skills add` style

```bash
npx skills add <owner>/tapeout-agentic-wallet
```

(Replace `<owner>` with the repo owner once published. The skill is discovered
by its `SKILL.md` frontmatter.)

### Option B — manual copy

Copy this folder into your agent's skills directory, e.g.:

```bash
# Claude Code / generic skills dir
cp -r tapeout-agentic-wallet ~/.claude/skills/

# or a project-local skills dir
cp -r tapeout-agentic-wallet ./.skills/
```

The agent then reads `SKILL.md` and loads `references/` and `scripts/` as
needed.

## Requirements

- Python 3 (stdlib only — **no pip dependencies**).
- Network access to a public BSC RPC endpoint (for read-only checks).
- The `baw` CLI (Binance Agentic Wallet) installed and signed in, for any
  write action.

## Layout

```
tapeout-agentic-wallet/
├── SKILL.md                     # main skill file (YAML frontmatter)
├── README.md                    # this file
├── references/
│   ├── ecosystem.md             # map of TapeOut products
│   ├── baw-commands.md          # baw CLI usage patterns
│   ├── safety-checklist.md      # pre-transaction checklist
│   └── contracts.md             # addresses + on-chain verification
└── scripts/
    ├── tapeout_read.py          # read-only BSC RPC checks (JSON out)
    └── preview.py               # transaction preview + approval gate
```

## Quick start

```bash
# Read-only: BEM total supply
python3 scripts/tapeout_read.py total-supply \
  --token 0x5ce033B2bFCa3Af30b3e8C8457DeaF776A8b695a

# Read-only: BEM balance of an address
python3 scripts/tapeout_read.py bem-balance --address 0x<holder>

# Preview a mint (no --approved => preview only, exit code 3)
python3 scripts/preview.py --action mint-shares --asset BEM --amount 100 \
  --from 0x<agent> --to 0xf86a0d9164554957bc59c91cfa46b818ebda1cee \
  --chain bsc --price 0.0001 --gas 0.0005 --fees 0.0002
```

Both scripts support `--help`.

## Safety model

1. **Read-only by default.** `tapeout_read.py` never signs or sends.
2. **Preview gate.** `preview.py` refuses to emit an "approved" verdict unless
   `--approved` is passed, and refuses outright if required fields are missing.
3. **Explicit approval.** No write action proceeds without the user approving
   the exact action (asset, amount, source, destination, chain, price, gas,
   fees, net).
4. **Verify-first contracts.** Every address must be re-verified on-chain and
   against official `@TapeOutWorld` links before use.
5. **Known hazards encoded.** NFT-into-own-container lock, plain-transfer-to-
   contract loss, one-win-per-block mint races, stale quotes, and slippage vs
   sell tax are all called out in `references/safety-checklist.md`.

## Disclaimer

This project is an **independent, community-built helper**. It is **not
affiliated with, endorsed by, or sponsored by TapeOut or Binance**. Contract
addresses, CLI behavior, and product details can change at any time. Always
verify on-chain and from official sources before transacting. Nothing here is
financial advice. Use at your own risk.
