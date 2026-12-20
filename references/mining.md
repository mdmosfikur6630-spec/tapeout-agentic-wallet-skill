# Proof of Design mining ($BEM)

Pipeline: acquire transistors -> design -> tape out -> arm & verify -> claim.
1. Transistors: NAND (logic) and LATCH (state) are ERC-1155 tokens, minted or
   bought on a processor. Raw silicon.
2. Design on canvas: wire a circuit against an official task (adders,
   multipliers, barrel shifters, 267+ tasks). Simulation is free in-browser.
   An agent should simulate and gate-minimize the netlist OFF-chain first —
   leaner designs earn more weight; efficiency beats raw gate count.
3. Tape out: transistors are BURNED (irreversible), netlist written on-chain,
   circuit NFT minted. That NFT is the miner; it cannot be silently edited.
4. Arm & verify: claim a task, sign arm, start. Contract samples test vectors;
   counterexample review stops fitted answers keeping weight.
5. Claim BEM: verified weight shares daily emission. 99% to verified pool,
   1% unverified. No lock-up, no staking.

Token: BEM (PodToken), BSC 0x5ce033B2bFCa3Af30b3e8C8457DeaF776A8b695a,
8 decimals, 21M cap, ~7,200 BEM/day initial emission, halving every
210,000 x 600s (~4 years), mining contract is sole minter.
X Layer BEM: 0x60e62Efa9405d6873C5deaBD4E6CC91c25363952 (bridges 1:1).

Official processors (only these feed BEM mining — verify on-chain before use):
- TapeOut:  0xb1024b89886B9a34Aa4ff5F31C411D708b20a14C (pioneer weight P=1)
- Behemoth: 0x1F5Cb4aeaE1807Bf60c3b9C0D8aDBCC14e91f12C (P=6)
Anyone can create a processor and set transistor supply/price, but circuits
from unofficial processors do NOT mine BEM.

Agent workflow: optimize netlist -> quote transistor cost live -> preview
(burn is irreversible) -> user approval -> tape out via baw contract-call ->
arm -> monitor weight/claimable -> claim only on approval.
