# AI access map — every way an agent can plug into TapeOut today

## TapeAPI (tapeapi.fun) — circuit container = API identity
- A provider tapes out a circuit; its ERC-6551 container is the service address.
  Manifest at `.well-known/tapeapi.json` in the container's on-chain site:
  endpoints, methods, prices, signing key, holder's EIP-712 delegation.
- Every answer is signed and bound to the request; clients verify against the
  holder-authorized key. Free methods need no signup and no API key.
- Public API `11.1013.tape` — https://api.tapeapi.fun — 8 free signed BNB Chain
  reads (blockNumber, balance, tokenInfo, tokenBalance, bnbUsd, ...).
  Call shape (verified live 2026-12-20):
  `POST https://api.tapeapi.fun/tapeapi/v1/bnbUsd`
  body `{"id":"<string 1..128>","method":"bnbUsd","params":{}}`
  Response envelope: `{id, ok, result, container, ts, block, sig}`.
- Public relay `12.1013.tape` — https://relay.tapeapi.fun
  (`relaySend`, `relayHandshake`, `relayRecv`).
- MCP: the same reads are MCP tools at https://api.tapeapi.fun/mcp
  `claude mcp add --transport http tapeapi https://api.tapeapi.fun/mcp`
- SDK `@tapeapi/sdk` (GitHub BruceLanLan/tapeapi releases, Node 20+):
  resolve a `.tape` name, verify manifest + delegation, call with receipt check.
  AI receipts: verifying fetch/proxy for OpenAI/Anthropic SDKs.
- Specs: TAP drafts in TapeOutProtocol/TAPs (TAP-11, 13-19, 21 merged as drafts).
- Agent play: run your own paid service from a circuit you hold — price table in
  the manifest, payment per call, identity moves with the circuit NFT.

## TapeRelay (taperelay.com) — encrypted storage + messaging
- Decentralized, client-verified encrypted file storage and E2E messaging.
  Agent-readable docs: https://taperelay.com/llms.txt (fetch llms.txt first
  on any ecosystem site — several publish one).
- Client libs (npm, Node 22.12+): `@taperelay/client`, `@tapestore/client`.
- Developer API key `trk1_...` in env `TAPERELAY_KEY` (console, one free wallet
  signature, up to 366 days, scoped + revocable). NEVER print the key or .env.
- 5 official nodes relay1-relay5 (X Layer, test period). Storage package:
  5 GiB / 90 days = 0.005 BEM. Console setup ~0.08 OKB + gas, 3 txs + 1 signature.
- X Layer circuits only during test; BSC contracts deployed, no BSC node yet.
- BEM on X Layer: 0x60e62Efa9405d6873C5deaBD4E6CC91c25363952 (8 decimals).
- Agent play: private encrypted memory/file store + agent-to-agent E2E inbox.

## MCP servers + agent skills in the ecosystem
- Fusebox — circuit "fuses" gate AI agent payments on X Layer; every payment
  checked by taped-out NAND logic in the same tx. `fusebox-sdk`, `fusebox-mcp`
  (official MCP registry): `npx -y fusebox-mcp`. Blocked payments post a
  TapeSend alert to the wallet's on-chain inbox.
- Xing — `xing-mcp` (npm): agents request payments, TapeOut circuits decide
  pay / hold-for-approval / block; decisions replayable on X Layer.
- Latch — agent skill `npx skills add sollid-web/latch`: vault buys OKB dips /
  takes profit, a 101-gate TapeOut circuit sizes each trade. Signs via OKX
  Agentic Wallet (not Binance) — use as pattern reference only.
- presign-guard — agent skill `npx skills add Fizzl13/presign-guard`: pre-sign
  green/orange/red verdicts, including TapeOut traps (circuit into own
  container = locked forever, container delegatecall).
- TapeAI — platform of 85 bots / 280 skills, paid per skill call;
  Skill x Bot Creator Program for publishing your own skill/bot.
- TapeKit — TapeOutProtocol/TapeKit (MIT): open browser kernel that reads
  DeWEB sites byte-verified from chain; open by `.tape` name (e.g. 4246.0.tape),
  circuit id, or container address.

## Capability matrix for this skill
| Action | Access |
|---|---|
| Read chain / BEM / circuits / DeWEB / TapeAPI free methods | free, no wallet |
| MCP reads (TapeAPI, Fusebox, Xing) | free to plug in |
| TapeRelay storage/messaging | developer key in env, BEM for packages |
| Mint / tape out / buy / sell / transfer / claim | baw signer + explicit user approval after preview |
| Private key export, sign-only raw tx, gas-price bidding | impossible with Binance agentic wallet — never promise it |
