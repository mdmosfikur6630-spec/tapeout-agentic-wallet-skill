# Pre-Transaction Safety Checklist

Run this checklist **before every write action**. If any box cannot be ticked,
stop and ask the user. This is not optional.

## 0. Hard rules (never violate)

1. **Never move funds, mint, buy, sell, or transfer without explicit user
   approval for that exact action**, given *after* a full preview.
2. **Verify every contract on-chain before acting.** Never trust a website
   quote, a screenshot, or a chat message alone.
3. **Never plain-transfer BNB or tokens to a mint/token/pair contract.** Send
   the exact calldata the contract expects; a bare transfer is usually lost.
4. **Never transfer a circuit NFT into its own ERC-6551 container.** It locks
   the NFT forever.
5. **Check one-win-per-block mint races and stale quotes** (mint cost vs market
   value) before minting shares.
6. **Slippage must exceed the sell tax** on $BEM swaps, or the swap reverts or
   loses value.

## 1. Identity & session

- [ ] `baw whoami` shows the expected `.ai` Agent ID.
- [ ] Session is valid (not expired). If expired, `baw login` + user approves.
- [ ] The `from` address in the preview equals the agent wallet address.

## 2. Contract verification (on-chain, not from a website)

- [ ] `python3 scripts/tapeout_read.py code --address <contract>` returns
      `isContract: true`.
- [ ] The address matches the official `@TapeOutWorld` link (cross-checked).
- [ ] For tokens: `token-info` shows the expected `name`/`symbol`/`decimals`.
- [ ] For circuits: `owner-of` shows the expected current owner.

## 3. Full preview (asset, amount, source, destination, chain, price, gas, fees, net)

- [ ] `python3 scripts/preview.py ...` was run and the output shown to the user.
- [ ] **Asset** — exactly which token/NFT, by address, not just a symbol.
- [ ] **Amount** — exact amount, with decimals accounted for.
- [ ] **Source** — the agent wallet address.
- [ ] **Destination** — the exact contract/recipient address.
- [ ] **Chain** — correct chain (BSC mainnet for the addresses in this skill).
- [ ] **Price** — the quote used, and how fresh it is.
- [ ] **Gas** — estimated cost, and the `--gasLimit` cap you will pass.
- [ ] **Fees** — protocol/DEX fees, and the $BEM sell tax if selling.
- [ ] **Net** — what actually leaves the wallet (amount + gas + fees).

## 4. Action-specific checks

### Minting shares
- [ ] Mint cost vs current market value — is the quote stale?
- [ ] One-win-per-block race: could another minter win the block and waste gas?
- [ ] The mint call is the contract's mint function, not a plain BNB transfer.

### Buying / selling $BEM
- [ ] Slippage setting **> sell tax** (for sells).
- [ ] Router address verified on-chain.
- [ ] Allowance is the minimum needed (not unlimited unless user insists).
- [ ] Price impact acceptable; reserves read via `pair-reserves`.

### Transferring a circuit NFT
- [ ] Destination is **not** the NFT's own container.
- [ ] Destination address verified on-chain.
- [ ] User understands the transfer is irreversible.

### Approvals
- [ ] Spender address verified on-chain.
- [ ] Allowance is the minimum needed for the action.

## 5. Approval gate

- [ ] The user has explicitly approved **this exact action** (all nine fields).
- [ ] Re-run `preview.py` with `--approved` and confirm the verdict is
      `APPROVED - safe to hand to baw contract-call`.
- [ ] Only now hand the exact call to `baw contract-call`.

## 6. After the action

- [ ] Report the tx hash / result to the user.
- [ ] Re-read balances with `tapeout_read.py` to confirm the expected change.
- [ ] If anything is unexpected, stop and report — do not "fix" it with more
      transactions.
