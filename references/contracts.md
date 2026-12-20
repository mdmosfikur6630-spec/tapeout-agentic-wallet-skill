# Known Contracts & On-Chain Verification

> **VERIFY-FIRST.** Every address below is a *starting point*, not a source of
> trust. Re-verify each address on-chain **and** against official
> `@TapeOutWorld` links before any transaction. Never hardcode trust.

## BSC mainnet addresses

| Name | Address | Status |
| --- | --- | --- |
| `$BEM` token | `0x5ce033B2bFCa3Af30b3e8C8457DeaF776A8b695a` | verify-first |
| `PublicTapeOut` processor | `0xf86a0d9164554957bc59c91cfa46b818ebda1cee` | verify-first |

Chain: **BSC mainnet** (chain id `56`).

## How to verify each on-chain

Use `scripts/tapeout_read.py` (read-only, no wallet, no approval needed).

### 1. Is it actually a contract?

```bash
python3 scripts/tapeout_read.py code \
  --address 0x5ce033B2bFCa3Af30b3e8C8457DeaF776A8b695a
```

Expect `"isContract": true` and a non-zero `codeSizeBytes`. If it is `false`,
the address is an EOA or empty — **stop**.

### 2. Verify the $BEM token identity

```bash
python3 scripts/tapeout_read.py token-info \
  --token 0x5ce033B2bFCa3Af30b3e8C8457DeaF776A8b695a
```

Expect `name`/`symbol` = `BEM` and `decimals` = `8`. If the symbol or decimals
differ from what the user expects, **stop** — you may be pointed at a fake.

### 3. Verify the processor

```bash
python3 scripts/tapeout_read.py code \
  --address 0xf86a0d9164554957bc59c91cfa46b818ebda1cee
```

Expect `"isContract": true`. To confirm it behaves like the processor, read a
circuit owner:

```bash
python3 scripts/tapeout_read.py owner-of \
  --contract 0xf86a0d9164554957bc59c91cfa46b818ebda1cee \
  --token-id <id>
```

A revert here can mean the token id does not exist — that is a valid on-chain
answer, not necessarily a wrong address. Cross-check the id with the user.

### 4. Read a balance

```bash
python3 scripts/tapeout_read.py bem-balance --address 0x<holder>
```

### 5. Read DEX reserves (for price sanity)

```bash
python3 scripts/tapeout_read.py pair-reserves --pair 0x<lp-pair>
```

## Raw `eth_call` equivalents

If you prefer raw JSON-RPC (any public BSC RPC), these are the exact calls the
script makes. Selectors are the first 4 bytes of `keccak256(signature)`.

| Check | `to` | `data` |
| --- | --- | --- |
| contract exists | `<addr>` | `eth_getCode` (not `eth_call`) |
| `name()` | token | `0x06fdde03` |
| `symbol()` | token | `0x95d89b41` |
| `decimals()` | token | `0x313ce567` |
| `totalSupply()` | token | `0x18160ddd` |
| `balanceOf(addr)` | token | `0x70a08231` + addr padded to 32 bytes |
| `ownerOf(id)` | NFT | `0x6352211e` + id padded to 32 bytes |
| `getReserves()` | pair | `0x0902f1ac` |
| `token0()` | pair | `0x0dfe1681` |
| `token1()` | pair | `0xd21220a7` |

Example (curl):

```bash
curl -s -X POST https://bsc-dataseed.binance.org/ \
  -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","method":"eth_call","params":[{"to":"0x5ce033B2bFCa3Af30b3e8C8457DeaF776A8b695a","data":"0x18160ddd"},"latest"],"id":1}'
```

## Red flags — stop and ask the user

- `isContract` is `false` for an address that should be a contract.
- Token `symbol`/`decimals` do not match expectations.
- The address does not appear in official `@TapeOutWorld` links.
- A website quote disagrees with on-chain reserves.
- The destination is the NFT's own container (see `safety-checklist.md`).
