#!/usr/bin/env python3
"""
Standalone zero-dependency verifier for Release 105:
  - GF(2^128) (AES-GCM / GHASH polynomial):       636 ANDs (AD=1, symmetric U==V)
  - GF(2^128) (Wiedemann / Binius tower basis):   636 ANDs (AD=1, symmetric U==V)
  - GF(2^409) (NIST FIPS 186-4 B-409 / K-409):  2,256 ANDs (AD=1, symmetric U==V)
  - GF(2^571) (NIST FIPS 186-4 B-571 / K-571):  3,315 ANDs (AD=1, symmetric U==V)

For EVERY multiplier across ALL THREE formats (.slp, tensors/*.txt, bristol/*.bristol):
  1. Verifies zero NOT/XNOR gates, zero dead gates, exact AND/XOR/total/GD/AD counts.
  2. Symbolically extracts exact (U, V, W) bilinear factors from the AD=1 .slp circuit
     and Bristol Fashion netlist, verifying U == V (100% symmetric bilinear rank) and
     exact agreement with tensors/*.txt.
  3. Algebraically proves EXACT field multiplication across ALL m^2 basis pairs
     (equivalent to an exact proof over all 2^(2m) input pairs: 2^256, 2^818, 2^1142!).
"""
import json, pathlib, time

ROOT = pathlib.Path(__file__).resolve().parent

POLY_128 = (1 << 128) | (1 << 7) | (1 << 2) | (1 << 1) | 1
POLY_409 = (1 << 409) | (1 << 87) | 1
POLY_571 = (1 << 571) | (1 << 10) | (1 << 5) | (1 << 2) | 1

def gf_mul(a, b, mod, m):
    r = 0
    while b:
        if b & 1: r ^= a
        b >>= 1; a <<= 1
        if (a >> m) & 1: a ^= mod
    return r

def binius_wiedemann_mul(a, b, level=7):
    if a == 0 or b == 0: return 0
    if level == 0: return a & b
    half = 1 << (level - 1)
    mask = (1 << half) - 1
    a0, a1 = a & mask, a >> half
    b0, b1 = b & mask, b >> half
    p0 = binius_wiedemann_mul(a0, b0, level - 1)
    p1 = binius_wiedemann_mul(a1, b1, level - 1)
    p2 = binius_wiedemann_mul(a0 ^ a1, b0 ^ b1, level - 1)
    if level == 1:
        return (p0 ^ p1) | ((p2 ^ p0) << 1)
    p1_x = binius_wiedemann_mul(p1, 1 << (half >> 1), level - 1)
    return (p0 ^ p1) | ((p2 ^ p0 ^ p1 ^ p1_x) << half)

def ref_for_id(cid):
    if cid == "gf2128_ghash_mul": return 128, lambda a, b: gf_mul(a, b, POLY_128, 128), POLY_128
    if cid == "gf2128_binius_tower_mul": return 128, lambda a, b: binius_wiedemann_mul(a, b, 7), None
    if cid == "gf2409_nist_mul": return 409, lambda a, b: gf_mul(a, b, POLY_409, 409), POLY_409
    if cid == "gf2571_nist_mul": return 571, lambda a, b: gf_mul(a, b, POLY_571, 571), POLY_571
    raise ValueError(cid)

def parse_slp_and_extract_uvw(path, m):
    inputs = outputs = None
    gates = []
    for raw in path.read_text().splitlines():
        s = raw.strip()
        if not s or s.startswith("#"): continue
        if s.startswith("Inputs:"): inputs = s.split()[1:]
        elif s.startswith("Outputs:"): outputs = s.split()[1:]
        else:
            op, o, a, b = s.split()
            assert op in ("AND", "XOR"), f"Forbidden gate {op}"
            gates.append((op, o, a, b))
    assert len(inputs) == 2 * m and len(outputs) == m
    # Dead gate check
    live = set(outputs)
    for op, o, a, b in reversed(gates):
        if o in live: live.add(a); live.add(b)
    assert all(g[1] in live for g in gates), "Dead gate detected!"
    # Depth + symbolic bilinear extraction (AD == 1)
    depth = {w: 0 for w in inputs}
    adepth = {w: 0 for w in inputs}
    lin_a = {f"a{i}": (1 << i) for i in range(m)}
    lin_b = {f"b{i}": (1 << i) for i in range(m)}
    and_masks = {}
    U_list, V_list = [], []
    n_and = n_xor = 0
    for op, o, a, b in gates:
        assert a in depth and b in depth
        depth[o] = max(depth[a], depth[b]) + 1
        if op == "AND":
            adepth[o] = max(adepth[a], adepth[b]) + 1
            assert adepth[o] == 1, "Expected AD=1"
            # Must be (linear in a) AND (linear in b)
            if a in lin_a and b in lin_b:
                u, v = lin_a[a], lin_b[b]
            elif b in lin_a and a in lin_b:
                u, v = lin_a[b], lin_b[a]
            else:
                raise AssertionError(f"Non-bilinear AND gate {o}")
            idx = len(U_list)
            U_list.append(u); V_list.append(v)
            and_masks[o] = (1 << idx)
            n_and += 1
        else:
            adepth[o] = max(adepth[a], adepth[b])
            if a in lin_a and b in lin_a: lin_a[o] = lin_a[a] ^ lin_a[b]
            elif a in lin_b and b in lin_b: lin_b[o] = lin_b[a] ^ lin_b[b]
            else:
                assert a in and_masks and b in and_masks
                and_masks[o] = and_masks[a] ^ and_masks[b]
            n_xor += 1
    gd = max(depth[y] for y in outputs)
    ad = max(adepth[y] for y in outputs)
    W_list = [0] * n_and
    for out_bit, y in enumerate(outputs):
        mask = and_masks[y]
        while mask:
            lsb = mask & -mask
            W_list[lsb.bit_length() - 1] |= (1 << out_bit)
            mask ^= lsb
    uvw = list(zip(U_list, V_list, W_list))
    return {"total": len(gates), "and": n_and, "xor": n_xor, "gd": gd, "ad": ad}, uvw

def parse_bristol_and_extract_uvw(path, m):
    lines = [ln.strip() for ln in path.read_text().splitlines() if ln.strip()]
    n_gates, n_wires = map(int, lines[0].split())
    assert lines[1] == f"2 {m} {m}" and lines[2] == f"1 {m}"
    assert len(lines) == 3 + n_gates
    lin_a = {i: (1 << i) for i in range(m)}
    lin_b = {m + i: (1 << i) for i in range(m)}
    and_masks = {}
    U_list, V_list = [], []
    for ln in lines[3:]:
        parts = ln.split()
        assert parts[0] == "2" and parts[1] == "1"
        a, b, o = int(parts[2]), int(parts[3]), int(parts[4])
        op = parts[5]
        if op == "AND":
            if a in lin_a and b in lin_b: u, v = lin_a[a], lin_b[b]
            elif b in lin_a and a in lin_b: u, v = lin_a[b], lin_b[a]
            else: raise AssertionError("Non-bilinear Bristol AND")
            idx = len(U_list)
            U_list.append(u); V_list.append(v)
            and_masks[o] = (1 << idx)
        elif op == "XOR":
            if a in lin_a and b in lin_a: lin_a[o] = lin_a[a] ^ lin_a[b]
            elif a in lin_b and b in lin_b: lin_b[o] = lin_b[a] ^ lin_b[b]
            else: and_masks[o] = and_masks[a] ^ and_masks[b]
        else:
            raise AssertionError(f"Unexpected op {op}")
    W_list = [0] * len(U_list)
    for bit in range(m):
        mask = and_masks[n_wires - m + bit]
        while mask:
            lsb = mask & -mask
            W_list[lsb.bit_length() - 1] |= (1 << bit)
            mask ^= lsb
    return n_gates, list(zip(U_list, V_list, W_list))

def verify_uvw_exact(m, uvw, ref_fn, mod_poly=None):
    r = len(uvw)
    U = [t[0] for t in uvw]; V = [t[1] for t in uvw]; W = [t[2] for t in uvw]
    for i in range(m):
        exp_b = [0] * m
        ai = 1 << i
        if mod_poly is not None:
            prod = ai
            for j in range(m):
                x = prod
                while x:
                    lsb = x & -x
                    exp_b[lsb.bit_length() - 1] |= (1 << j)
                    x ^= lsb
                prod <<= 1
                if (prod >> m) & 1:
                    prod ^= mod_poly
        else:
            for j in range(m):
                x = ref_fn(ai, 1 << j)
                while x:
                    lsb = x & -x
                    exp_b[lsb.bit_length() - 1] |= (1 << j)
                    x ^= lsb
        act = [k for k in range(r) if (U[k] >> i) & 1]
        got_b = [0] * m
        for blk_start in range(0, len(act), 8):
            blk = act[blk_start:blk_start + 8]
            nb = len(blk)
            lut = [0] * (1 << nb)
            for idx_b, kk in enumerate(blk):
                vk = V[kk]; bit = 1 << idx_b
                for s in range(bit): lut[s | bit] = lut[s] ^ vk
            sel = [0] * m
            for idx_b, kk in enumerate(blk):
                bit = 1 << idx_b; x = W[kk]
                while x:
                    lsb = x & -x
                    sel[lsb.bit_length() - 1] |= bit
                    x ^= lsb
            for b in range(m):
                sb = sel[b]
                if sb: got_b[b] ^= lut[sb]
        assert got_b == exp_b, f"Exact bilinear tensor mismatch at i={i}!"

def main():
    idx = json.loads((ROOT / "circuits" / "index.json").read_text())
    t0 = time.time()
    for c in idx["circuits"]:
        cid = c["id"]
        m, ref_fn, mod_poly = ref_for_id(cid)
        stats, uvw_slp = parse_slp_and_extract_uvw(ROOT / c["slp_file"], m)
        assert stats["and"] == c["and"] and stats["xor"] == c["xor"] and stats["total"] == c["total"]
        assert stats["gd"] == c["gd"] and stats["ad"] == c["ad"] == 1
        assert all(u == v for u, v, w in uvw_slp), f"{cid}: expected symmetric U == V!"
        # Verify plain-text tensor matches SLP identically
        uvw_txt = [tuple(int(x, 16) for x in ln.split()) for ln in (ROOT / c["tensor_file"]).read_text().splitlines() if ln.strip() and not ln.startswith("#")]
        assert uvw_txt == uvw_slp, f"{cid}: tensor txt != slp"
        # Verify Bristol Fashion netlist matches SLP identically
        bn, uvw_br = parse_bristol_and_extract_uvw(ROOT / c["bristol_file"], m)
        assert bn == c["total"] and uvw_br == uvw_slp, f"{cid}: bristol != slp"
        # Exact algebraic proof across ALL m^2 basis pairs (all 2^(2m) inputs!)
        verify_uvw_exact(m, uvw_slp, ref_fn, mod_poly=mod_poly)
        print(f"[PASS] {cid:26s} | {stats['and']:4d} AND (sym), {stats['xor']:6d} XOR, {stats['total']:6d} total, GD={stats['gd']:2d}, AD=1 | all {m*m:,} basis pairs (2^{2*m}) verified across .slp/.txt/.bristol!")
    print(f"\nALL {len(idx['circuits'])} SYMMETRIC BILINEAR CIRCUITS, TENSORS & BRISTOL NETLISTS PASSED 100% EXACT PROOF ({time.time()-t0:.2f}s).")

if __name__ == "__main__":
    main()
