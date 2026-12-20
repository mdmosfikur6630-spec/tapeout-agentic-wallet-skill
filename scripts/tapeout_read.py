#!/usr/bin/env python3
"""tapeout_read.py - read-only BSC RPC checks for the TapeOut ecosystem.

Stdlib only (no pip deps). Never signs, never sends, never needs a key.
All calls are eth_call / eth_getCode / eth_blockNumber against public RPCs.

Usage examples:
  python3 tapeout_read.py --help
  python3 tapeout_read.py bem-balance --address 0x0000...0000
  python3 tapeout_read.py total-supply --token 0x5ce033B2bFCa3Af30b3e8C8457DeaF776A8b695a
  python3 tapeout_read.py token-info --token 0x5ce033B2bFCa3Af30b3e8C8457DeaF776A8b695a
  python3 tapeout_read.py pair-reserves --pair 0x<addr>
  python3 tapeout_read.py owner-of --contract 0x<erc721> --token-id 1
  python3 tapeout_read.py code --address 0x<addr>
  python3 tapeout_read.py block-number

Output is JSON on stdout. Exit code 0 on success, non-zero on failure.
"""

import argparse
import json
import sys
import urllib.request
import urllib.error

# Public BSC mainnet RPC endpoints, tried in order until one answers.
RPC_FALLBACKS = [
    "https://bsc-dataseed.binance.org/",
    "https://bsc-dataseed1.defibit.io/",
    "https://bsc-dataseed1.ninicoin.io/",
    "https://bsc-dataseed2.defibit.io/",
    "https://bsc-dataseed3.ninicoin.io/",
    "https://bsc.publicnode.com",
]

# Known TapeOut ecosystem contracts (BSC mainnet). VERIFY ON-CHAIN before use.
KNOWN = {
    "bem_token": "0x5ce033B2bFCa3Af30b3e8C8457DeaF776A8b695a",
    "public_tapeout_processor": "0xf86a0d9164554957bc59c91cfa46b818ebda1cee",
}

# 4-byte function selectors (keccak256 of signature, first 4 bytes).
SEL = {
    "totalSupply()": "0x18160ddd",
    "name()": "0x06fdde03",
    "symbol()": "0x95d89b41",
    "decimals()": "0x313ce567",
    "balanceOf(address)": "0x70a08231",
    "ownerOf(uint256)": "0x6352211e",
    "getReserves()": "0x0902f1ac",
    "token0()": "0x0dfe1681",
    "token1()": "0xd21220a7",
}


class RpcError(Exception):
    pass


def _rpc_call(url, method, params, timeout=15):
    payload = json.dumps(
        {"jsonrpc": "2.0", "method": method, "params": params, "id": 1}
    ).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/json", "User-Agent": "tapeout-read/1.0"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        body = json.loads(resp.read().decode("utf-8"))
    if "error" in body:
        raise RpcError(str(body["error"]))
    return body.get("result")


def rpc(method, params, rpc_url=None):
    """Try the given RPC, else walk the fallback list (two passes)."""
    urls = [rpc_url] if rpc_url else list(RPC_FALLBACKS)
    last_err = None
    for _pass in range(2):
        for url in urls:
            try:
                return _rpc_call(url, method, params)
            except (urllib.error.URLError, RpcError, TimeoutError, OSError) as exc:
                last_err = exc
                continue
    raise RpcError("all RPC endpoints failed: %s" % last_err)


def eth_call(to, data, rpc_url=None):
    return rpc("eth_call", [{"to": to, "data": data}, "latest"], rpc_url)


def _strip_0x(hexstr):
    return hexstr[2:] if hexstr.startswith("0x") else hexstr


def _word(hexstr, index):
    """Return the index-th 32-byte word (hex, no 0x) of a hex string."""
    h = _strip_0x(hexstr)
    start = index * 64
    return h[start : start + 64]


def _to_int(hexstr):
    if hexstr in (None, "", "0x"):
        return 0
    return int(_strip_0x(hexstr), 16)


def _decode_string(hexstr):
    """Decode an ABI-encoded dynamic string return value."""
    h = _strip_0x(hexstr)
    if len(h) < 128:
        # Some tokens return bytes32 instead of a dynamic string.
        raw = bytes.fromhex(h.ljust(64, "0")[:64])
        return raw.rstrip(b"\x00").decode("utf-8", "replace")
    offset = int(h[0:64], 16) * 2
    length = int(h[offset : offset + 64], 16)
    data = h[offset + 64 : offset + 64 + length * 2]
    return bytes.fromhex(data).decode("utf-8", "replace")


def _pad_address(addr):
    a = _strip_0x(addr).lower()
    if len(a) != 40:
        raise ValueError("invalid address: %s" % addr)
    return a.rjust(64, "0")


def _pad_uint(value):
    return format(int(value), "x").rjust(64, "0")


def _is_address(addr):
    a = _strip_0x(addr)
    return len(a) == 40 and all(c in "0123456789abcdefABCDEF" for c in a)


def cmd_block_number(args):
    return {"blockNumber": _to_int(rpc("eth_blockNumber", []))}


def cmd_code(args):
    code = rpc("eth_getCode", [args.address, "latest"])
    size = len(_strip_0x(code)) // 2
    return {
        "address": args.address,
        "isContract": size > 0,
        "codeSizeBytes": size,
    }


def cmd_token_info(args):
    token = args.token
    name = _decode_string(eth_call(token, SEL["name()"]))
    symbol = _decode_string(eth_call(token, SEL["symbol()"]))
    decimals = _to_int(eth_call(token, SEL["decimals()"]))
    supply_raw = _to_int(eth_call(token, SEL["totalSupply()"]))
    return {
        "token": token,
        "name": name,
        "symbol": symbol,
        "decimals": decimals,
        "totalSupplyRaw": str(supply_raw),
        "totalSupply": supply_raw / (10 ** decimals) if decimals else supply_raw,
    }


def cmd_total_supply(args):
    decimals = 0
    try:
        decimals = _to_int(eth_call(args.token, SEL["decimals()"]))
    except Exception:
        decimals = 0
    raw = _to_int(eth_call(args.token, SEL["totalSupply()"]))
    return {
        "token": args.token,
        "decimals": decimals,
        "totalSupplyRaw": str(raw),
        "totalSupply": raw / (10 ** decimals) if decimals else raw,
    }


def cmd_bem_balance(args):
    token = args.token or KNOWN["bem_token"]
    decimals = _to_int(eth_call(token, SEL["decimals()"]))
    data = SEL["balanceOf(address)"] + _pad_address(args.address)
    raw = _to_int(eth_call(token, data))
    return {
        "token": token,
        "holder": args.address,
        "decimals": decimals,
        "balanceRaw": str(raw),
        "balance": raw / (10 ** decimals) if decimals else raw,
    }


def cmd_pair_reserves(args):
    reserves = eth_call(args.pair, SEL["getReserves()"])
    r0 = _to_int(_word(reserves, 0))
    r1 = _to_int(_word(reserves, 1))
    ts = _to_int(_word(reserves, 2))
    out = {"pair": args.pair, "reserve0Raw": str(r0), "reserve1Raw": str(r1),
           "blockTimestampLast": ts}
    try:
        out["token0"] = "0x" + _word(eth_call(args.pair, SEL["token0()"]), 0)[24:]
        out["token1"] = "0x" + _word(eth_call(args.pair, SEL["token1()"]), 0)[24:]
    except Exception:
        pass
    return out


def cmd_owner_of(args):
    res = eth_call(args.contract, SEL["ownerOf(uint256)"] + _pad_uint(args.token_id))
    owner = "0x" + _word(res, 0)[24:]
    return {
        "contract": args.contract,
        "tokenId": args.token_id,
        "owner": owner,
        "exists": owner != "0x" + "0" * 40,
    }


def build_parser():
    p = argparse.ArgumentParser(
        prog="tapeout_read.py",
        description="Read-only BSC RPC checks for the TapeOut ecosystem "
        "(no keys, no signing, no transactions).",
        epilog="All output is JSON. Known BEM token: %s" % KNOWN["bem_token"],
    )
    p.add_argument("--rpc", help="override RPC endpoint (default: public fallback list)")
    sub = p.add_subparsers(dest="command", required=True)

    sp = sub.add_parser("block-number", help="current BSC block number")
    sp.set_defaults(func=cmd_block_number)

    sp = sub.add_parser("code", help="check whether an address is a contract")
    sp.add_argument("--address", required=True)
    sp.set_defaults(func=cmd_code)

    sp = sub.add_parser("token-info", help="name/symbol/decimals/totalSupply of a token")
    sp.add_argument("--token", required=True)
    sp.set_defaults(func=cmd_token_info)

    sp = sub.add_parser("total-supply", help="totalSupply of a token")
    sp.add_argument("--token", required=True)
    sp.set_defaults(func=cmd_total_supply)

    sp = sub.add_parser("bem-balance", help="BEM balance of an address")
    sp.add_argument("--address", required=True)
    sp.add_argument("--token", default=None, help="override token (default: BEM)")
    sp.set_defaults(func=cmd_bem_balance)

    sp = sub.add_parser("pair-reserves", help="getReserves() of a Pancake-style pair")
    sp.add_argument("--pair", required=True)
    sp.set_defaults(func=cmd_pair_reserves)

    sp = sub.add_parser("owner-of", help="ownerOf(tokenId) of an ERC-721 circuit")
    sp.add_argument("--contract", required=True)
    sp.add_argument("--token-id", required=True, type=int)
    sp.set_defaults(func=cmd_owner_of)

    return p


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if getattr(args, "address", None) and not _is_address(args.address):
        print(json.dumps({"error": "invalid address: %s" % args.address}))
        return 2
    try:
        result = args.func(args)
    except Exception as exc:  # noqa: BLE001 - surface any failure as JSON
        print(json.dumps({"error": str(exc)}))
        return 1
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
