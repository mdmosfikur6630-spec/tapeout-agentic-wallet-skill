---
name: tapeout-agentic-wallet
description: >
  Access the TapeOut ecosystem (Proof of Design, circuits as NFTs, ERC-6551
  containers, DeWEB .tape on-chain websites, $BEM token, TapeSend messaging,
  TapeRelay nodes, TapeCode, TapeAI skills/bots) using a Binance Agentic Wallet
  (baw CLI) as the signer. Use when the user asks to check a TapeOut wallet or
  .ai Agent ID, read a $BEM balance, inspect a circuit (owner, container,
  metadata), read a DeWEB site, send a TapeSend message, mint circuit shares,
  buy or sell $BEM, run a circuit, or list TapeOut ecosystem tools. Trigger
  phrases: "tapeout", "tape out", "proof of design", "circuit nft", "deweb",
  ".tape site", "bem token", "$BEM", "tapesend", "taperelay", "tapecode",
  "tapeai", "binance agentic wallet", "baw", ".ai agent id", "mint shares",
  "run a circuit". ALWAYS preview and get explicit user approval before any
  action that moves funds, mints, buys, sells, or transfers.
---

# TapeOut Agentic Wallet

Use a **Binance Agentic Wallet** (`baw` CLI) as the signer to access the
**TapeOut** ecosystem. This skill is read-first and approval-gated: it can
inspect everything on-chain, but it never moves value without the user
explicitly approving the exact action after a full preview.

## What TapeOut is

- **Proof of Design** — TapeOut's core primitive: a design (a circuit) is
  committed on-chain as proof it was created, then minted, owned, run, traded.
- **Circuits as NFTs** — a circuit is an NFT on a **processor contract** that
  mints circuits, tracks ownership, and runs them.
- **Containers (ERC-6551)** — circuits can have a token-bound account that
  holds assets on the circuit's behalf.
- **DeWEB** — on-chain websites addressed by `.tape` names.
- **$BEM** — the ecosystem token (has a sell tax).
- **TapeSend** — on-chain messaging between addresses/agents.
- **TapeRelay** — nodes that relay/execute network work.
- **TapeCode** — the code/design authoring surface for circuits.
- **TapeAI** — the agent-facing skills/bots layer. **This skill is one of
  them.**

See `references/ecosystem.md` for the full map.

## The Binance Agentic Wallet model (know the limits)

- Identified by a **`.ai` Agent ID**.
- **MPC wallet** — signing is multi-party computation.
- **NO private key export.** There is no key/seed to export. Never ask for one.
- **NO sign-only / raw-tx mode.** You cannot get a signed raw transaction to
  broadcast yourself.
- **`baw contract-call` signs AND broadcasts itself** in one step.
- **NO gas-price option.** The only gas control is a **`--gasLimit` cap**.
- **The sign-in session expires.** Re-authenticate with `baw login` when it does.
- **The user must approve in the Binance app.** Every signing request surfaces
  in the user's Binance app; the agent cannot bypass this.

See `references/baw-commands.md` for command patterns.

## HARD SAFETY RULES (never violate)

1. **Never move funds, mint, buy, sell, or transfer without explicit user
   approval for that exact action**, given *after* a full preview.
2. **Verify contracts on-chain before acting.** Never trust a website quote
   alone.
3. **Never plain-transfer BNB or tokens to a mint/token/pair contract.** Send
   the exact calldata the contract expects; a bare transfer is usually lost.
4. **Never transfer a circuit NFT into its own ERC-6551 container.** It locks
   the NFT forever.
5. **Check one-win-per-block mint races and stale quotes** (mint cost vs market
   value) before minting shares.
6. **Slippage must exceed the sell tax** on $BEM swaps, or the swap reverts or
   loses value.

Full checklist: `references/safety-checklist.md`.

## Known contracts (BSC mainnet) — VERIFY-FIRST

| Name | Address |
| --- | --- |
| `$BEM` token | `0x5ce033B2bFCa3Af30b3e8C8457DeaF776A8b695a` |
| `PublicTapeOut` processor | `0xf86a0d9164554957bc59c91cfa46b818ebda1cee` |

**Re-verify every address on-chain and from official `@TapeOutWorld` links
before any transaction. Never hardcode trust.** See `references/contracts.md`.

## Tools in this skill

- `scripts/tapeout_read.py` — read-only BSC RPC checks (balances, totalSupply,
  pair reserves, circuit ownerOf). No wallet, no approval.
- `scripts/preview.py` — builds a human-readable transaction preview and
  refuses to proceed without `--approved`. Never sends anything.

## Workflows

### 1. Check wallet / agent id
```bash
baw whoami          # shows the .ai Agent ID
baw status          # session state
```
If the session expired, run `baw login` and have the user approve in the app.

### 2. Read $BEM balance
```bash
python3 scripts/tapeout_read.py bem-balance --address 0x<holder>
```
Read-only; no wallet or approval needed.

### 3. Inspect a circuit (owner, container, metadata)
```bash
python3 scripts/tapeout_read.py owner-of \
  --contract 0xf86a0d9164554957bc59c91cfa46b818ebda1cee --token-id <id>
```
Then read metadata from the circuit's token URI (read-only). Check whether the
circuit has an ERC-6551 container before proposing any transfer.

### 4. Read a DeWEB site
Reading a `.tape` site is read-only. Fetch the site content; do not sign
anything. Publishing/updating is a write action → use the preview flow.

### 5. Send a TapeSend message (prepare only)
Build the message and preview it. **Do not broadcast** without explicit
approval:
```bash
python3 scripts/preview.py --action send-tapesend --asset <msg> \
  --amount 0 --from 0x<agent> --to 0x<recipient> --chain bsc
```

### 6. Mint shares (preview flow)
```bash
# 1. recon
python3 scripts/tapeout_read.py code --address 0xf86a0d9164554957bc59c91cfa46b818ebda1cee
# 2. preview (no --approved)
python3 scripts/preview.py --action mint-shares --asset BEM --amount <n> \
  --from 0x<agent> --to 0xf86a0d9164554957bc59c91cfa46b818ebda1cee \
  --chain bsc --price <p> --gas <g> --fees <f>
# 3. show the user, get explicit approval, re-run with --approved
# 4. only then: baw contract-call ... (signs + broadcasts)
```
Before minting: check the one-win-per-block race and whether the quote is stale
(mint cost vs market value).

### 7. Buy / sell $BEM (preview flow)
```bash
python3 scripts/preview.py --action buy-bem --asset BNB --amount <n> \
  --from 0x<agent> --to 0x<router> --chain bsc \
  --price <p> --gas <g> --fees <f>
```
For sells, set slippage **above the sell tax**. Verify the router on-chain and
keep allowances minimal.

### 8. Run a circuit
```bash
python3 scripts/preview.py --action run-circuit --asset <circuit> \
  --amount <n> --from 0x<agent> --to 0xf86a0d9164554957bc59c91cfa46b818ebda1cee \
  --chain bsc --gas <g> --fees <f>
```
Preview, get approval, then `baw contract-call`.

### 9. List ecosystem tools
See `references/ecosystem.md` for the product map and routing table.

## The approval gate (applies to every write action)

1. Gather **all** fields: asset, amount, source, destination, chain, price,
   gas, fees, net.
2. Run `scripts/preview.py` **without** `--approved` and show the output.
3. Ask the user to approve **this exact action**.
4. Re-run with `--approved`; confirm the verdict is
   `APPROVED - safe to hand to baw contract-call`.
5. Only now call `baw contract-call` (which signs + broadcasts; the user still
   approves in the Binance app).

## Disclaimer

This skill is an independent, community-built helper. It is **not affiliated
with, endorsed by, or sponsored by TapeOut or Binance**. Contract addresses and
CLI behavior can change; always verify on-chain and from official sources. Use
at your own risk.

## Deep AI access (v2)
Read `references/ai-access.md` for the full map: TapeAPI signed APIs + MCP
(`https://api.tapeapi.fun/mcp`), TapeRelay encrypted storage/messaging,
Fusebox/Xing MCP payment gates, Latch + presign-guard skills, TapeAI
bots/skills, TapeKit DeWEB kernel. Mining: `references/mining.md`.
Markets/fees: `references/markets.md`. DeWEB/TapeSend: `references/deweb.md`.
Free signed reads: `python3 scripts/tapeapi_read.py bnbUsd`.
Interesting agent plays: run a paid TapeAPI service from your circuit,
agent inbox via TapeSend, encrypted memory via TapeRelay, fuse-gated
spending, BEM mining with gate-minimized netlists, publish a .tape site.
