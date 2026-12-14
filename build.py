"""Builds CHEM.8xp, the one CHEM LOCK IN program for the TI-84 Plus CE.

src/main*.txt hold the program. A line like `@NUMIN "PROMPT:"` is replaced
by src/macros/NUMIN.txt (with %ARG% set to the prompt), so shared steps are
written once but the final program is a single file. {NAMES}-style tags are
filled with the element tables below.

Run: python build.py   (needs: pip install tivars)
"""
import re
from pathlib import Path

ROOT = Path(__file__).parent

SYMBOLS = """H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni
Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La
Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn
Fr Ra Ac Th Pa U Np Pu Am Cm Bk Cf Es Fm Md No Lr Rf Db Sg Bh Hs Mt Ds Rg Cn Nh Fl Mc
Lv Ts Og""".split()

NAMES = """HYDROGEN HELIUM LITHIUM BERYLLIUM BORON CARBON NITROGEN OXYGEN FLUORINE NEON
SODIUM MAGNESIUM ALUMINUM SILICON PHOSPHORUS SULFUR CHLORINE ARGON POTASSIUM CALCIUM
SCANDIUM TITANIUM VANADIUM CHROMIUM MANGANESE IRON COBALT NICKEL COPPER ZINC GALLIUM
GERMANIUM ARSENIC SELENIUM BROMINE KRYPTON RUBIDIUM STRONTIUM YTTRIUM ZIRCONIUM
NIOBIUM MOLYBDENUM TECHNETIUM RUTHENIUM RHODIUM PALLADIUM SILVER CADMIUM INDIUM TIN
ANTIMONY TELLURIUM IODINE XENON CESIUM BARIUM LANTHANUM CERIUM PRASEODYMIUM NEODYMIUM
PROMETHIUM SAMARIUM EUROPIUM GADOLINIUM TERBIUM DYSPROSIUM HOLMIUM ERBIUM THULIUM
YTTERBIUM LUTETIUM HAFNIUM TANTALUM TUNGSTEN RHENIUM OSMIUM IRIDIUM PLATINUM GOLD
MERCURY THALLIUM LEAD BISMUTH POLONIUM ASTATINE RADON FRANCIUM RADIUM ACTINIUM THORIUM
PROTACTINIUM URANIUM NEPTUNIUM PLUTONIUM AMERICIUM CURIUM BERKELIUM CALIFORNIUM
EINSTEINIUM FERMIUM MENDELEVIUM NOBELIUM LAWRENCIUM RUTHERFORDIUM DUBNIUM SEABORGIUM
BOHRIUM HASSIUM MEITNERIUM DARMSTADTIUM ROENTGENIUM COPERNICIUM NIHONIUM FLEROVIUM
MOSCOVIUM LIVERMORIUM TENNESSINE OGANESSON""".split()

# Standard atomic weights as printed on most school periodic tables
# (whole numbers = most stable isotope of an element with no stable form).
MASS = [1.008, 4.003, 6.94, 9.012, 10.81, 12.01, 14.01, 16.00, 19.00, 20.18,
        22.99, 24.31, 26.98, 28.09, 30.97, 32.06, 35.45, 39.95, 39.10, 40.08,
        44.96, 47.87, 50.94, 52.00, 54.94, 55.85, 58.93, 58.69, 63.55, 65.38,
        69.72, 72.63, 74.92, 78.97, 79.90, 83.80, 85.47, 87.62, 88.91, 91.22,
        92.91, 95.95, 98, 101.07, 102.91, 106.42, 107.87, 112.41, 114.82, 118.71,
        121.76, 127.60, 126.90, 131.29, 132.91, 137.33, 138.91, 140.12, 140.91, 144.24,
        145, 150.36, 151.96, 157.25, 158.93, 162.50, 164.93, 167.26, 168.93, 173.05,
        174.97, 178.49, 180.95, 183.84, 186.21, 190.23, 192.22, 195.08, 196.97, 200.59,
        204.38, 207.2, 208.98, 209, 210, 222, 223, 226, 227, 232.04,
        231.04, 238.03, 237, 244, 243, 247, 247, 251, 252, 257,
        258, 259, 262, 267, 268, 269, 270, 277, 278, 281,
        282, 285, 286, 289, 290, 293, 294, 294]


def group(z):
    rows = [(1, 2), (3, 10), (11, 18), (19, 36), (37, 54), (55, 86), (87, 118)]
    for first, last in rows:
        if first <= z <= last:
            break
    if z == 1:
        return 1
    if z == 2:
        return 18
    if first in (3, 11):                     # periods 2 and 3: groups 1,2,13-18
        k = z - first
        return k + 1 if k < 2 else k + 11
    if first >= 55:                          # f-block rows: La/Ac are group 3
        if 58 <= z <= 71 or 90 <= z <= 103:
            return 0
        k = z - first
        return k + 1 if k < 3 else k - 13
    return z - first + 1


GROUPS = [group(z) for z in range(1, 119)]
assert len(SYMBOLS) == len(NAMES) == len(MASS) == 118
assert GROUPS[25] == 8 and GROUPS[55] == 2 and GROUPS[56] == 3 and GROUPS[71] == 4
assert GROUPS[78] == 11 and GROUPS[85] == 18 and GROUPS[117] == 18 and GROUPS[57] == 0

FILL = {
    "{SYMU}": "".join(s.upper().ljust(2) for s in SYMBOLS),
    "{SYMM}": "".join(s.ljust(2) for s in SYMBOLS),
    "{NAMES}": "".join(n.ljust(13) for n in NAMES),
    "{MASS}": "{" + ",".join(f"{m:g}" for m in MASS) + "}",
    "{GROUPS}": "{" + ",".join(map(str, GROUPS)) + "}",
}
assert max(map(len, NAMES)) <= 13


# NUMIN and FMT are long and used in many places, so the program keeps one
# copy of each at the end and jumps there. The caller puts a return number in
# L₁(1); the copy jumps back to the matching label. (The TI-84 has no
# subroutines inside one program; a whole-program copy at every use would pass
# the 64 KB program limit.) Calls must not sit inside If-Then, For or While
# blocks, so the TI-84's block tracking stays simple.
SUBS = {"NUMIN": ("NU", "θ"), "FMT": ("FM", "Z")}
CALLS = {name: 0 for name in SUBS}


def macro(name, arg=""):
    body = (ROOT / "src" / "macros" / f"{name}.txt").read_text().rstrip("\n")
    return expand(body.replace("%ARG%", arg))


def call(name):
    CALLS[name] += 1
    k = CALLS[name]
    lbl, prefix = SUBS[name]
    ret = prefix + "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"[k]
    return f"{{{k}}}→L₁\nGoto {lbl}\nLbl {ret}"


def expand(code):
    out = []
    for line in code.split("\n"):
        m = re.fullmatch(r"@(\w+)(?: (.*))?", line)
        if not m:
            out.append(line)
        elif m.group(1) == "NUMIN":
            out.append(m.group(2) + "→Str5\n" + call("NUMIN"))
        elif m.group(1) == "NUMINP":
            out.append(call("NUMIN"))
        elif m.group(1) in SUBS:
            out.append(call(m.group(1)))
        else:
            out.append(macro(m.group(1), m.group(2) or ""))
    return "\n".join(out)


def check_calls_outside_blocks(code):
    depth = 0
    for line in code.split("\n"):
        if line == "Then" or line.startswith(("For(", "While ")):
            depth += 1
        elif line == "End":
            depth -= 1
        elif line in ("Goto NU", "Goto FM"):
            assert depth == 0, "a NUMIN/FMT call is inside a block"


def notes():
    """CLASS NOTES section from NOTES.md: # starts a chapter, --- a new screen."""
    import textwrap
    chapters = []
    for block in re.split(r"^# ", (ROOT / "NOTES.md").read_text(), flags=re.M)[1:]:
        title, body = block.split("\n", 1)
        chapters.append((title.strip(), body))
    assert len(chapters) <= 8 and all(len(t) <= 20 for t, _ in chapters)
    lines = ["Lbl W", 'Menu("CLASS NOTES",' + ",".join(
        f'"{t}",W{i}' for i, (t, _) in enumerate(chapters, 1)) + ',"BACK",N)']
    for i, (title, body) in enumerate(chapters, 1):
        lines.append(f"Lbl W{i}")
        screens = []
        for page in (p.strip() for p in body.split("---")):
            wrapped = []
            for para in page.splitlines():
                wrapped += textwrap.wrap(para, 26)
            screens += [wrapped[k:k + 9] for k in range(0, len(wrapped), 9)]
        for n, scr in enumerate(screens, 1):
            lines.append("ClrHome")
            lines.append("Disp " + ",".join(f'"{l}"' for l in [f"{title} {n}/{len(screens)}"] + scr))
            lines.append("Pause ")
        lines.append("Goto W")
    return "\n".join(lines)


def source():
    for k in CALLS:
        CALLS[k] = 0
    code = "\n".join(p.read_text().rstrip("\n") for p in sorted((ROOT / "src").glob("main*.txt")))
    code = expand(code) + "\n" + notes()
    for name, (lbl, prefix) in SUBS.items():
        body = macro(name)
        back = "\n".join(f"If L₁(1)={k}\nGoto {prefix}{'0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'[k]}"
                         for k in range(1, CALLS[name] + 1))
        code += f"\nLbl {lbl}\n{body}\n{back}"
    check_calls_outside_blocks(code)
    for k, v in FILL.items():
        code = code.replace(k, v)
    return code


if __name__ == "__main__":
    from tivars.types import TIProgram

    code = source()
    for s in re.findall(r'^Disp (.*)$', code, re.M):
        for part in re.findall(r'(?:^|,)"([^"]*)"(?=,|$)', s):
            assert len(part) <= 26, part
    labels = re.findall(r"^Lbl (\S+)$", code, re.M)
    assert len(labels) == len(set(labels)), "duplicate label"
    for g in re.findall(r"Goto (\S+)$", code, re.M) + [g for m in re.findall(r"^Menu\((.*)$", code, re.M)
                                                    for g in re.findall(r'",([A-Zθ0-9]{1,2})(?=[,)])', m)]:
        assert g in labels, ("jump to missing label", g)
    two_byte = {0x5C, 0x5D, 0x5E, 0x60, 0x61, 0x62, 0x63, 0x7E, 0xAA, 0xBB, 0xEF}
    for lit in set(re.findall(r'"([^"\n]*)"', code)):
        if len(lit) > 1:
            t = TIProgram(name="CHK")
            t.load_string('"' + lit)
            data, i, n = bytes(t.data), 0, 0
            while i < len(data):
                i += 2 if data[i] in two_byte else 1
                n += 1
            assert n - 1 == len(lit), ("a character is not one calculator token", lit[:30])
    p = TIProgram(name="CHEM")
    p.load_string(code)
    assert p.string() == code, "program did not survive conversion"
    (ROOT / "build").mkdir(exist_ok=True)
    p.save(str(ROOT / "build" / "CHEM.8xp"))
    (ROOT / "build" / "CHEM.txt").write_text(code + "\n")
    print(f"CHEM.8xp  {len(p.data)} bytes, {code.count(chr(10)) + 1} lines")
