# TapeOut Ecosystem Map

TapeOut is an on-chain hardware/design ecosystem. This file is a map of its
products so an agent can route a user request to the right workflow. Treat
every address and product name here as **verify-first**: confirm on-chain and
from official `@TapeOutWorld` links before acting.

## Core concepts

### Proof of Design
TapeOut's core primitive: a design (a circuit) is committed on-chain as proof
that it was created, and can be minted, owned, run, and traded. "Proof of
Design" is the reason a circuit exists as an on-chain object rather than a
file.

### Circuits as NFTs
A circuit is represented as an NFT on a **processor contract**. The processor
is the contract that mints circuit NFTs, tracks ownership, and runs circuits.
On BSC mainnet the public processor is:

- `PublicTapeOut` processor: `0xf86a0d9164554957bc59c91cfa46b818ebda1cee`
  (**verify on-chain before use** — see `contracts.md`).

Each circuit NFT has an `ownerOf(tokenId)`, metadata, and possibly an attached
container (below).

### Containers (ERC-6551)
Circuits can have an **ERC-6551 token-bound account** ("container"): a smart
account owned by the NFT. The container can hold assets on behalf of the
circuit.

> **CRITICAL SAFETY RULE:** never transfer a circuit NFT *into its own
> container*. The container is owned by the NFT, so the NFT would own itself
> and be locked forever. This is unrecoverable.

### DeWEB — on-chain websites (`.tape` names)
DeWEB hosts websites fully on-chain, addressed by `.tape` names. Reading a
DeWEB site is a read-only operation (no signing). Publishing/updating a site
is a write operation and follows the normal approval flow.

### $BEM token
The ecosystem token. On BSC mainnet:

- `$BEM`: `0x5ce033B2bFCa3Af30b3e8C8457DeaF776A8b695a`
  (**verify on-chain before use**).

$BEM has a **sell tax**. Any swap that sells $BEM must set slippage **above**
the sell tax, or the transaction reverts or loses value.

### TapeSend — messaging
TapeSend is on-chain messaging between addresses/agents. Sending a message is
a write operation. This skill's default is **prepare only**: build the message
and preview it, do not broadcast without explicit approval.

### TapeRelay — nodes
TapeRelay nodes relay/execute work for the network. Running or interacting
with a relay node is an operational action; verify the node's contract/address
on-chain before sending anything to it.

### TapeCode
TapeCode is the code/design authoring surface for circuits. Authoring is
off-chain; committing/minting the result is on-chain.

### TapeAI — skills & bots
TapeAI is the agent-facing layer: skills and bots that let AI agents interact
with the ecosystem. **This skill (`tapeout-agentic-wallet`) is one such
skill**, using a Binance Agentic Wallet as the signer.

## How the pieces fit

```
user request
   │
   ▼
TapeAI skill (this package)  ──reads──▶  BSC RPC (read-only, tapeout_read.py)
   │
   ├─ preview.py  ──▶  human-readable preview  ──▶  user approval
   │
   ▼
baw CLI (Binance Agentic Wallet)  ──signs + broadcasts──▶  BSC
   │
   ▼
TapeOut contracts: processor (circuits/NFTs), $BEM, DeWEB, TapeSend, TapeRelay
```

## Routing table

| User wants to... | Workflow | Reference |
| --- | --- | --- |
| Check wallet / agent id | `baw` session + agent id | `baw-commands.md` |
| Read $BEM balance | `tapeout_read.py bem-balance` | `contracts.md` |
| Inspect a circuit | `tapeout_read.py owner-of` + metadata | `contracts.md` |
| Read a DeWEB site | read-only fetch | this file |
| Send a TapeSend message | prepare + preview | `safety-checklist.md` |
| Mint shares | preview flow | `safety-checklist.md` |
| Buy / sell $BEM | preview flow | `safety-checklist.md` |
| Run a circuit | preview flow | `safety-checklist.md` |
| List ecosystem tools | this file | — |
