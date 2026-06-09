#!/usr/bin/env python3
from collections import Counter
import sys

WORDS = [
    "FIESTA",
    "GREMIO",
    "INVITACION",
    "CELEBRACION",
    "ANIVERSARIO",
]

def letter_counts(word):
    return Counter(word)

def combined_set_requirement():
    total = Counter()
    for w in WORDS:
        total.update(letter_counts(w))
    return total

REQ = combined_set_requirement()
EASY_LETTERS = set(['N','O','C','E','I','A'])

def parse_input(text):
    counts = Counter()
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if ':' in line:
            a,b = line.split(':',1)
            letter = a.strip().upper()
            try:
                val = int(b.strip())
            except:
                continue
            counts[letter] = val
        else:
            parts = line.split()
            if len(parts) >= 2 and parts[0].isalpha():
                letter = parts[0].upper()
                try:
                    val = int(parts[1])
                except:
                    continue
                counts[letter] = val
    return counts

def max_sets_without_trades(counts):
    possible = float('inf')
    for l,need in REQ.items():
        possible = min(possible, counts.get(l,0)//need)
    if possible==float('inf'):
        return 0
    return possible

def feasible_for_k(counts, k):
    # deficits and surplus relative to k sets
    deficits = 0
    surplus = 0
    for l, need in REQ.items():
        have = counts.get(l,0)
        req = need * k
        if have < req:
            deficits += req - have
        else:
            surplus += have - req
    # trades needed = deficits (one purchased letter per trade)
    trades_needed = deficits
    # can sacrifice only from surplus letters; require 10 per trade
    return surplus >= 10 * trades_needed, deficits, surplus

def find_best_k(counts):
    # try increasing k until infeasible
    total_letters = sum(counts.values())
    # upper bound for k without trades
    ub = max_sets_without_trades(counts) + total_letters  # loose upper bound
    k = 0
    best = 0
    for cand in range(0, 1000):
        ok, deficits, surplus = feasible_for_k(counts, cand)
        if ok:
            best = cand
        else:
            if cand > best + 200:
                break
    return best

def plan_sacrifices_and_buys(counts, k):
    # compute deficits
    deficits_map = {}
    for l,need in REQ.items():
        req = need * k
        have = counts.get(l,0)
        if have < req:
            deficits_map[l] = req - have
    trades = sum(deficits_map.values())

    # compute surplus buckets
    surplus_map = {}
    for l,need in REQ.items():
        req = need * k
        have = counts.get(l,0)
        if have > req:
            surplus_map[l] = have - req

    # also include letters not in REQ as pure surplus
    for l,h in counts.items():
        if l not in REQ and h>0:
            surplus_map[l] = surplus_map.get(l,0) + h

    # pick sacrifices from surplus_map until 10*trades consumed
    to_remove = {}
    need_remove = 10 * trades
    # sort surplus preferring easy-to-find letters first, then by largest available
    def surplus_pref_key(item):
        l, avail = item
        return (0 if l in EASY_LETTERS else 1, -avail)

    for l,avail in sorted(surplus_map.items(), key=surplus_pref_key):
        if need_remove <= 0:
            break
        take = min(avail, need_remove)
        to_remove[l] = take
        need_remove -= take

    if need_remove>0:
        # fallback: remove from any letters (least needed first)
        # fallback: prefer removing easy letters first, then by least required and most available
        def fallback_key(item):
            l, have = item
            return (0 if l in EASY_LETTERS else 1, REQ.get(l,0), -have)

        for l,have in sorted(counts.items(), key=fallback_key):
            if need_remove<=0:
                break
            can = have - (REQ.get(l,0)*k if REQ.get(l,0) else 0)
            if can<=0:
                continue
            take = min(can, need_remove)
            to_remove[l] = to_remove.get(l,0)+take
            need_remove -= take

    buys = deficits_map.copy()

    return trades, to_remove, buys

def pretty_print(counts):
    for l in sorted(counts.keys()):
        print(f"{l}: {counts[l]}")

def main():
    if sys.stdin.isatty():
        print("Digite as quantidades (ex: A: 57), termine com EOF (Ctrl+D):")
    text = sys.stdin.read()
    if not text.strip():
        # example defaults
        text = '''A: 57
B: 2
C: 42
E: 73
F: 6
G: 10
I: 57
L: 6
M: 7
N: 78
O: 64
R: 39
S: 15
T: 27
V: 22
'''
        print("Usando exemplo fornecido:\n")

    counts = parse_input(text)
    for ch in REQ:
        if ch not in counts:
            counts[ch]=0

    best_k = find_best_k(counts)
    trades_needed = sum(max(0, REQ[l]*best_k - counts.get(l,0)) for l in REQ)
    trades, to_remove, buys = plan_sacrifices_and_buys(counts, best_k)

    print(f"Max sets completos (conjunto de 5 palavras): {best_k}")
    print(f"Trades (10 letras -> 1 letra) necessários: {trades_needed}")
    print("\nLetras a comprar:")
    if buys:
        for l,n in sorted(buys.items()):
            print(f"  {l}: {n}")
    else:
        print("  Nenhuma")

    print("\nLetras a sacrificar (remover):")
    if to_remove:
        for l,n in sorted(to_remove.items()):
            print(f"  {l}: {n}")
    else:
        print("  Nenhuma")

    print("\nRequisitos por set (total de todas 5 palavras):")
    for l in sorted(REQ.keys()):
        print(f"  {l}: {REQ[l]}")

    # calcular letras restantes após sacrificar, comprar e formar os sets
    result = counts.copy()
    for l,n in to_remove.items():
        result[l] = result.get(l, 0) - n
        if result[l] < 0:
            result[l] = 0
    for l,n in buys.items():
        result[l] = result.get(l, 0) + n

    # subtrair letras usadas para formar os k sets completos
    for l, need in REQ.items():
        used = need * best_k
        result[l] = result.get(l, 0) - used
        if result[l] < 0:
            result[l] = 0

    print("\nLetras restantes após sacrificar e comprar:")
    all_letters = sorted(set(list(result.keys()) + list(REQ.keys())))
    for l in all_letters:
        print(f"  {l}: {result.get(l,0)}")

if __name__=='__main__':
    main()
