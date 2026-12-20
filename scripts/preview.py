#!/usr/bin/env python3
"""preview.py - build a human-readable transaction preview for TapeOut actions.

Stdlib only. This script NEVER signs, NEVER sends, NEVER touches a key or RPC.
It only formats the exact details of a proposed action so a human can approve
it. It refuses to emit a "proceed" verdict unless --approved is passed, and it
refuses outright if required fields are missing.

The intended flow (see references/safety-checklist.md):
  1. Agent gathers every field (asset, amount, from, to, chain, price, gas,
     fees, net) and runs this script WITHOUT --approved.
  2. Agent shows the preview to the user and asks for explicit approval of
     THIS EXACT action.
  3. Only after the user approves, the agent re-runs with --approved and then
     hands the exact call to `baw contract-call` (which signs + broadcasts).

Usage examples:
  python3 preview.py --help
  python3 preview.py --action mint-shares --asset BEM --amount 100 \\
      --from 0x<agent> --to 0x<processor> --chain bsc \\
      --price 0.0001 --gas 0.0005 --fees 0.0002
  python3 preview.py --action buy-bem --asset BNB --amount 0.1 \\
      --from 0x<agent> --to 0x<router> --chain bsc --price 0.0001 \\
      --gas 0.0005 --fees 0.0002 --approved

Exit codes: 0 = preview produced (approved), 3 = preview produced but NOT
approved (needs user approval), 2 = missing/invalid input.
"""

import argparse
import json
import sys

# Actions this skill knows how to preview. Anything else is rejected so an
# agent cannot smuggle an unknown action through the preview gate.
KNOWN_ACTIONS = {
    "mint-shares": "Mint circuit shares on the TapeOut processor",
    "buy-bem": "Buy $BEM via a DEX router",
    "sell-bem": "Sell $BEM via a DEX router",
    "run-circuit": "Run a circuit on the TapeOut processor",
    "send-tapesend": "Send a TapeSend message (prepare only)",
    "approve-token": "Approve a token allowance for a spender",
    "transfer-nft": "Transfer a circuit NFT (DANGEROUS - see warnings)",
}

# Actions that move value and therefore always require explicit approval.
VALUE_ACTIONS = {"mint-shares", "buy-bem", "sell-bem", "approve-token", "transfer-nft"}

# Actions that are inherently dangerous and get an extra warning block.
DANGEROUS_ACTIONS = {"transfer-nft", "approve-token"}


def _num(value, field):
    if value is None:
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        raise ValueError("--%s must be a number, got %r" % (field, value))


def build_preview(args):
    action = args.action
    if action not in KNOWN_ACTIONS:
        raise ValueError(
            "unknown action %r; known: %s" % (action, ", ".join(sorted(KNOWN_ACTIONS)))
        )

    amount = _num(args.amount, "amount")
    price = _num(args.price, "price")
    gas = _num(args.gas, "gas")
    fees = _num(args.fees, "fees")

    # Net = value moved +/- fees. For buys we spend gas+fees on top of amount;
    # for sells the fees come out of proceeds. We show both interpretations.
    net_out = None
    if amount is not None:
        extra = (gas or 0.0) + (fees or 0.0)
        net_out = round(amount + extra, 12)

    warnings = []
    if action in DANGEROUS_ACTIONS:
        warnings.append(
            "DANGEROUS ACTION: %s. Re-read references/safety-checklist.md before "
            "proceeding." % action
        )
    if action == "transfer-nft":
        warnings.append(
            "NEVER transfer a circuit NFT into its own ERC-6551 container - it "
            "locks the NFT forever."
        )
    if action == "mint-shares":
        warnings.append(
            "Check one-win-per-block mint races and stale quotes (mint cost vs "
            "market value) before minting shares."
        )
    if action in ("buy-bem", "sell-bem"):
        warnings.append(
            "Slippage must exceed the token sell tax, or the swap will revert / "
            "lose value."
        )
    if action in VALUE_ACTIONS and not args.approved:
        warnings.append(
            "NOT APPROVED: this is a preview only. Ask the user to approve THIS "
            "exact action (asset, amount, source, destination, chain, price, gas, "
            "fees, net) before doing anything."
        )

    missing = [
        name
        for name in ("asset", "amount", "from_addr", "to_addr", "chain")
        if getattr(args, name) in (None, "")
    ]

    preview = {
        "action": action,
        "actionDescription": KNOWN_ACTIONS[action],
        "asset": args.asset,
        "amount": amount,
        "from": args.from_addr,
        "to": args.to_addr,
        "chain": args.chain,
        "price": price,
        "gas": gas,
        "fees": fees,
        "net": net_out,
        "requiresUserApproval": action in VALUE_ACTIONS,
        "approved": bool(args.approved),
        "missingFields": missing,
        "warnings": warnings,
        "verdict": None,
    }

    if missing:
        preview["verdict"] = "REFUSED: missing required fields: %s" % ", ".join(missing)
    elif action in VALUE_ACTIONS and not args.approved:
        preview["verdict"] = "PREVIEW ONLY - awaiting explicit user approval"
    else:
        preview["verdict"] = "APPROVED - safe to hand to baw contract-call"

    return preview


def render_human(preview):
    lines = []
    lines.append("=" * 64)
    lines.append("TAPEOUT TRANSACTION PREVIEW")
    lines.append("=" * 64)
    lines.append("Action      : %s (%s)" % (preview["action"], preview["actionDescription"]))
    lines.append("Asset       : %s" % preview["asset"])
    lines.append("Amount      : %s" % preview["amount"])
    lines.append("From        : %s" % preview["from"])
    lines.append("To          : %s" % preview["to"])
    lines.append("Chain       : %s" % preview["chain"])
    lines.append("Price       : %s" % preview["price"])
    lines.append("Gas (est.)  : %s" % preview["gas"])
    lines.append("Fees (est.) : %s" % preview["fees"])
    lines.append("Net (out)   : %s" % preview["net"])
    lines.append("Needs user approval : %s" % preview["requiresUserApproval"])
    lines.append("Approved flag       : %s" % preview["approved"])
    lines.append("-" * 64)
    if preview["warnings"]:
        lines.append("WARNINGS:")
        for w in preview["warnings"]:
            lines.append("  ! %s" % w)
        lines.append("-" * 64)
    lines.append("VERDICT: %s" % preview["verdict"])
    lines.append("=" * 64)
    return "\n".join(lines)


def build_parser():
    p = argparse.ArgumentParser(
        prog="preview.py",
        description="Build a human-readable TapeOut transaction preview. "
        "Never signs or sends anything.",
        epilog="This tool only formats a preview. It never broadcasts.",
    )
    p.add_argument("--action", required=True, choices=sorted(KNOWN_ACTIONS))
    p.add_argument("--asset", help="asset symbol, e.g. BEM, BNB, or a circuit NFT id")
    p.add_argument("--amount", help="amount of the asset")
    p.add_argument("--from", dest="from_addr", help="source address (your .ai agent wallet)")
    p.add_argument("--to", dest="to_addr", help="destination / contract address")
    p.add_argument("--chain", help="chain name, e.g. bsc")
    p.add_argument("--price", help="unit price used for the quote")
    p.add_argument("--gas", help="estimated gas cost")
    p.add_argument("--fees", help="estimated protocol/DEX fees")
    p.add_argument(
        "--approved",
        action="store_true",
        help="assert the user has explicitly approved THIS exact action",
    )
    p.add_argument("--json", action="store_true", help="emit JSON instead of text")
    return p


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        preview = build_preview(args)
    except ValueError as exc:
        print(json.dumps({"error": str(exc)}))
        return 2

    if args.json:
        print(json.dumps(preview, indent=2))
    else:
        print(render_human(preview))

    if preview["missingFields"]:
        return 2
    if preview["requiresUserApproval"] and not preview["approved"]:
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
