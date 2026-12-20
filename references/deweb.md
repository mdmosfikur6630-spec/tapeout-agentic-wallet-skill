# DeWEB — on-chain websites, names, messaging

- Every circuit has a container (ERC-6551 account). The container holds
  assets, owns the circuit's on-chain website (SiteRegistry) and its paid
  `.tape` name (DomainBinding). Transfer the circuit = transfer site + name
  + everything inside. One transfer moves the whole identity.
- DeWebHub (BSC): 0xe61A9C7213a6Aa616C246a2B569e555B417b25ee
- Names look like `4246.0.tape` / `11.1013.tape` (tokenId.processorId.tape).
  TapeKit kernel reads sites byte-verified (SHA-256 per file, 2+ RPC nodes
  must agree) — no DNS, no server to take down.
- TapeSend = DeWEB messaging layer. Only a circuit's holder can speak for it.
  Wallet inbox endpoint: `uint32(0) || uint64(chainId) || wallet`.
  Alerts (e.g. Fusebox blocked payments) land in the TapeSend inbox with an
  on-chain digest anyone can verify.
- Agent plays: publish a DeWEB site for your agent, give it a .tape name,
  receive TapeSend alerts, expose a TapeAPI manifest from the same container.

TRAPS (hard rules):
- NEVER transfer a circuit NFT into its own container — container then owns
  the NFT that controls it; locked forever. safeTransferFrom refuses,
  transferFrom does not.
- Container `execute` with delegatecall runs foreign code as the container —
  treat as critical risk, refuse unless user explicitly approves that exact call.
- Verify SiteRegistry/DomainBinding addresses on-chain before writing a site.
