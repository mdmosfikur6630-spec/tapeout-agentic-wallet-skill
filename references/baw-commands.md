# Binance Agentic Wallet (`baw`) — command patterns

The **Binance Agentic Wallet** is the signer for this skill. It is an MPC
wallet tied to a `.ai` Agent ID. This file documents the usage patterns an
agent needs. Command names below are the stable, documented surface; always
run `baw --help` and `baw <cmd> --help` first, because the CLI evolves.

## The wallet model (read this before anything else)

- **`.ai` Agent ID** — the wallet is identified by an Agent ID (a `.ai` name),
  not by a raw key.
- **MPC wallet** — signing is done via multi-party computation.
- **NO private key export.** There is no command to export a private key or
  seed phrase. Do not look for one; do not ask the user for one.
- **NO sign-only / raw-tx mode.** You cannot get a signed raw transaction back
  to broadcast yourself. `baw contract-call` **signs and broadcasts in one
  step**.
- **NO gas-price option.** You cannot set the gas price. The only gas control
  is a **`--gasLimit` cap** (an upper bound on gas units, not a price).
- **Session expires.** A sign-in session is time-limited; when it expires you
  must re-authenticate.
- **User must approve in the Binance app.** Every signing request surfaces in
  the user's Binance app and requires the user to approve it there. The agent
  cannot bypass this.

## Session handling

```bash
# Check whether a session exists / who you are
baw whoami
baw status

# Sign in (opens / triggers approval in the Binance app)
baw login

# Sign out
baw logout
```

If a command fails with an auth/session error, the session expired: run
`baw login` again and have the user approve in the Binance app.

## Balances

```bash
# Native + token balances for the agent wallet
baw balance
baw balance --chain bsc

# A specific token
baw balance --chain bsc --token 0x5ce033B2bFCa3Af30b3e8C8457DeaF776A8b695a
```

For read-only checks that do not need the wallet at all, prefer
`scripts/tapeout_read.py` (no session, no approval).

## Approvals (ERC-20 allowance)

```bash
# Check current allowance
baw allowance --chain bsc \
  --token 0x5ce033B2bFCa3Af30b3e8C8457DeaF776A8b695a \
  --spender 0x<router-or-contract>

# Set an allowance (WRITE — requires user approval)
baw approve --chain bsc \
  --token 0x5ce033B2bFCa3Af30b3e8C8457DeaF776A8b695a \
  --spender 0x<router-or-contract> \
  --amount 100000000
```

Prefer the **minimum allowance** needed for the action. Never approve
`unlimited` unless the user explicitly asks for it and understands the risk.

## Contract calls (the only write path)

`baw contract-call` **signs and broadcasts**. There is no dry-run that returns
a signed tx; the closest thing is to preview with `scripts/preview.py` first.

```bash
baw contract-call \
  --chain bsc \
  --to 0xf86a0d9164554957bc59c91cfa46b818ebda1cee \
  --data 0x<abi-encoded-calldata> \
  --value 0 \
  --gasLimit 300000
```

Notes:
- `--value` is the native (BNB) amount in wei. Use `0` for pure token calls.
- `--gasLimit` is a **cap**, not a price. There is no `--gasPrice`.
- The call is broadcast by `baw` itself; you never see or handle a raw tx.
- The user approves in the Binance app before it goes through.

### Encoding calldata

Because there is no raw-tx mode, you must ABI-encode the calldata yourself and
pass it as `--data`. Encode with a tiny stdlib helper or by hand:

- selector = first 4 bytes of `keccak256("signature(args)")`
- each static arg = 32-byte big-endian, left-padded
- addresses = 20 bytes, left-padded to 32

Example: `transfer(address,uint256)` to `0x<to>` for `100000000`:
```
0xa9059cbb
000000000000000000000000<to-address-40-hex>
0000000000000000000000000000000000000000000000000000000005f5e100
```

## Typical end-to-end flow

```bash
# 1. Confirm identity + session
baw whoami

# 2. Read-only recon (no wallet needed)
python3 scripts/tapeout_read.py token-info \
  --token 0x5ce033B2bFCa3Af30b3e8C8457DeaF776A8b695a

# 3. Build a preview and show it to the user
python3 scripts/preview.py --action buy-bem --asset BNB --amount 0.1 \
  --from 0x<agent> --to 0x<router> --chain bsc \
  --price 0.0001 --gas 0.0005 --fees 0.0002

# 4. ONLY after explicit user approval, re-run with --approved, then:
baw contract-call --chain bsc --to 0x<router> --data 0x<calldata> \
  --value 100000000000000000 --gasLimit 300000
```

## Error handling

| Symptom | Meaning | Action |
| --- | --- | --- |
| auth / session error | session expired | `baw login`, user approves in app |
| user rejected | user declined in Binance app | stop; do not retry silently |
| gas limit exceeded | `--gasLimit` too low | raise the cap, re-preview, re-approve |
| execution reverted | contract rejected the call | re-verify args + contract on-chain |
