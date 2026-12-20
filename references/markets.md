# Markets — where BEM and circuits actually trade

BEM liquidity (verify live, shallow — price moves hard):
- PancakeSwap V3: BEM/USDT and BEM/WBNB (primary)
- Uniswap v4 pools on BSC, LBank listing
- Always re-quote on-chain/DEX before acting; yesterday's price is stale.
  Sell slippage must exceed any sell tax or the swap reverts.

Circuit / rig markets:
- tapeout.market — official marketplace
- Firsto terminal (tapeout.firsto.ai) — live transistor + circuit quotes,
  order book, batch orders
- OwlGate — rig marketplace, one-tap buys, floor sweeps, WBNB offers via
  Seaport, 0.75% fee per sale
- TapeHub — 1% protocol fee; Behemoth pool takes 5%
- Fab X (X Layer) — TapeOut on X Layer, mine FAB with NAND/LATCH circuits,
  circuits trade on the official market; BEM bridges 1:1 to X Layer

Agent rules: preview includes marketplace fee + gas + slippage; one approval
covers one asset/price/marketplace only; never plain-transfer funds to a
pair/token/mint contract; check one-win-per-block races on share mints and
compare mint cost vs live market value before minting (stale-quote trap).
