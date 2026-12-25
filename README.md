# tapeout-agentic-wallet-skill

An installable AI-agent skill that lets any agent that reads `SKILL.md`
(Claude Code, Codex, Cursor, OpenClaw/Hermes-style agents) access the
TapeOut ecosystem using a Binance Agentic Wallet (`baw` CLI) as the signer.

Read-first, approval-gated: the skill can inspect everything on-chain, but
it never moves value without the user explicitly approving the exact action
after a full preview. Silence is never consent.

## Install

```bash
npx skills add mdmosfikur6630-spec/tapeout-agentic-wallet-skill
```

Or copy this folder into your agent's skills directory manually. The skill
is discovered by its `SKILL.md` frontmatter.

## What it does

- Reads the TapeOut ecosystem on BSC mainnet: $BEM balances, token supply,
  DEX pair reserves, circuit ownership (`ownerOf`).
- Previews any write action (mint shares, buy/sell $BEM, run a circuit,
  send a TapeSend message, approvals, NFT transfers) as a human-readable
  summary with a hard approval gate.
- Documents the Binance Agentic Wallet model and its hard limits: no key
  export, no raw-transaction mode, no gas-price option, session expiry,
  in-app approval.
- Guides safe interaction with TapeOut products: Proof of Design, circuits
  as NFTs, ERC-6551 containers, DeWEB `.tape` sites, $BEM, TapeSend,
  TapeRelay, TapeCode, TapeAI.
- Plugs agents into the AI-native layer: TapeAPI signed APIs and MCP
  endpoint, TapeRelay encrypted storage and messaging, Fusebox/Xing payment
  gates, Proof of Design mining, and the BEM/circuit markets.

## Safety rules built in

1. Read on-chain first.
2. Preview the full numbers, zero signing.
3. The human approves the exact action.
4. Only then does the wallet sign.
5. Verify the result on-chain.

Includes the circuit-into-its-own-container lock trap warning,
one-win-per-block and stale-quote checks, and slippage above token tax.

## Requirements

- Python 3, standard library only. No pip dependencies.
- Network access to a public BSC RPC endpoint, for read-only checks.
- The `baw` CLI (Binance Agentic Wallet) installed and signed in, for any
  write action.

## Layout

```
tapeout-agentic-wallet-skill/
├── SKILL.md                     main skill file (YAML frontmatter)
├── README.md                    this file
├── references/
│   ├── ecosystem.md             map of TapeOut products
│   ├── ai-access.md             TapeAPI/MCP, TapeRelay, payment gates
│   ├── mining.md                Proof of Design mining pipeline
│   ├── markets.md               BEM + circuit markets and fees
│   ├── deweb.md                 .tape names, TapeSend, container trap
│   ├── baw-commands.md          baw CLI usage patterns
│   ├── safety-checklist.md      pre-transaction checklist
│   └── contracts.md             addresses + on-chain verification
└── scripts/
    ├── tapeout_read.py          read-only BSC RPC checks (JSON out)
    ├── tapeapi_read.py          free signed TapeAPI reads, no key
    └── preview.py               transaction preview + approval gate
```

The scripts are read-only. None of them sign or send.
