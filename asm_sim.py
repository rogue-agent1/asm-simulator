import argparse, sys

def run(code):
    regs = {"ax":0, "bx":0, "cx":0, "dx":0, "sp":255, "ip":0, "zf":0}
    mem = [0] * 256
    lines = [l.strip().split(";")[0].strip() for l in code.strip().split("\n") if l.strip() and not l.strip().startswith(";")]
    labels = {}
    for i, l in enumerate(lines):
        if l.endswith(":"): labels[l[:-1]] = i
    def val(s):
        s = s.strip()
        if s in regs: return regs[s]
        if s.startswith("[") and s.endswith("]"):
            addr = val(s[1:-1])
            return mem[addr % 256]
        return int(s, 0)
    def sett(s, v):
        s = s.strip()
        if s in regs: regs[s] = v & 0xFFFF
        elif s.startswith("[") and s.endswith("]"):
            mem[val(s[1:-1]) % 256] = v & 0xFF
    output = []
    while regs["ip"] < len(lines):
        line = lines[regs["ip"]]
        if line.endswith(":"): regs["ip"] += 1; continue
        parts = line.split(None, 1)
        op = parts[0].lower()
        args = [a.strip() for a in parts[1].split(",")] if len(parts) > 1 else []
        if op == "mov": sett(args[0], val(args[1]))
        elif op == "add": sett(args[0], val(args[0]) + val(args[1]))
        elif op == "sub":
            r = val(args[0]) - val(args[1])
            sett(args[0], r); regs["zf"] = 1 if r == 0 else 0
        elif op == "mul": sett(args[0], val(args[0]) * val(args[1]))
        elif op == "div":
            d = val(args[1])
            sett(args[0], val(args[0]) // d if d else 0)
        elif op == "inc": sett(args[0], val(args[0]) + 1)
        elif op == "dec":
            r = val(args[0]) - 1; sett(args[0], r); regs["zf"] = 1 if r == 0 else 0
        elif op == "cmp":
            r = val(args[0]) - val(args[1]); regs["zf"] = 1 if r == 0 else 0
        elif op == "jmp": regs["ip"] = labels[args[0]]; continue
        elif op == "jz" and regs["zf"]: regs["ip"] = labels[args[0]]; continue
        elif op == "jnz" and not regs["zf"]: regs["ip"] = labels[args[0]]; continue
        elif op == "push": regs["sp"] -= 1; mem[regs["sp"]] = val(args[0]) & 0xFF
        elif op == "pop": sett(args[0], mem[regs["sp"]]); regs["sp"] += 1
        elif op == "out": output.append(str(val(args[0])))
        elif op == "hlt": break
        regs["ip"] += 1
    return regs, output

def main():
    p = argparse.ArgumentParser(description="Assembly simulator")
    p.add_argument("file", nargs="?")
    p.add_argument("-c", "--code")
    p.add_argument("--regs", action="store_true")
    args = p.parse_args()
    if args.code: code = args.code.replace("\\n", "\n")
    elif args.file: code = open(args.file).read()
    else: code = sys.stdin.read()
    regs, output = run(code)
    if output: print("Output:", " ".join(output))
    if args.regs:
        for r in ["ax","bx","cx","dx","sp","ip","zf"]:
            print(f"  {r}: {regs[r]}")

if __name__ == "__main__":
    main()
