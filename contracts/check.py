"""Build the three independent source sets. Optionally check BaseScan hex exports."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def require(ok, label):
    if not ok:
        raise ValueError(label)


def check_hash(data, expected, label):
    require(hashlib.sha256(data).hexdigest() == expected, label)


def compile_set(folder, name):
    settings = json.loads((folder / "settings.json").read_text())
    sources = {p.relative_to(folder).as_posix(): {"content": p.read_bytes().decode("utf8")}
               for p in sorted(folder.rglob("*.sol"))}
    payload = dict(language="Solidity", sources=sources, settings=settings)
    raw = subprocess.check_output(["solc", "--standard-json"], input=json.dumps(payload).encode())
    output = json.loads(raw)
    for error in output.get("errors", []):
        require(error["severity"] != "error", error["formattedMessage"])
    result, = [contracts[name]["evm"] for contracts in output["contracts"].values() if name in contracts]
    return result


def verify_export(directory, row, evm, init):
    def read(suffix):
        text = (directory / (row["address"] + suffix)).read_text().strip()
        return bytes.fromhex(text.removeprefix("0x"))

    tx = read(".input")
    runtime = read(".runtime")
    require(tx.startswith(init), "creation mismatch")
    args = tx[len(init):]
    check_hash(tx, row["inputSHA256"], "transaction")
    check_hash(args, row["argumentsSHA256"], "constructor")
    check_hash(runtime, row["runtimeSHA256"], "runtime")
    deployed = evm["deployedBytecode"]
    code = bytearray.fromhex(deployed["object"])
    refs = deployed["immutableReferences"]
    if args:
        # solc 0.8.34 assigns AST IDs in declaration order here.
        # token, beneficiary, stream and cap (last cumulative value).
        values = [args[:32], args[32:64], args[64:96], args[-32:]]
        require(len(refs) == len(values), "immutable count")
        for key, value in zip(sorted(refs, key=int), values):
            for ref in refs[key]:
                pos = ref["start"]
                require(ref["length"] == 32, "immutable width")
                code[pos:pos + 32] = value
    require(code == runtime, "deployed bytecode mismatch")


if __name__ == "__main__":
    require(len(sys.argv) <= 2, "usage: check.py [hex-directory]")
    require("0.8.34+commit.80d5c536" in subprocess.check_output(["solc", "--version"], text=True), "solc version")
    rows = json.loads((ROOT / "deployments.json").read_text())
    base = json.loads((ROOT.parent / "data/base.json").read_text())
    expected = [base["token"]] + [r["address"] for r in base["accounts"] if r["installments"]]
    require([r["address"] for r in rows] == expected and len(rows) == 5, "deployment addresses")
    guide = (ROOT / "README.md").read_text(encoding="utf8")
    for record in rows:
        link = "https://basescan.org/address/" + record["address"] + "#code"
        status = record["basescan"]
        require(status["url"] == link and status["status"] == "Exact Match"
                and "[Exact Match](" + link + ")" in guide, "BaseScan record mismatch")
    builds = {k: compile_set(ROOT / k, "ProSI" if k == "token" else "ProSIVesting")
              for k in ("token", "market", "vesting")}
    for row in rows:
        evm = builds[row["build"]]
        init = bytes.fromhex(evm["bytecode"]["object"])
        check_hash(init, row["creationSHA256"], row["address"])
        if len(sys.argv) == 2:
            verify_export(Path(sys.argv[1]), row, evm, init)
        print(row["address"], "creation + input + runtime OK" if len(sys.argv) == 2 else "creation OK")
