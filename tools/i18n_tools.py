"""Outils i18n autonomes (sans GNU gettext).

Permet de generer et compiler les traductions Django sans installer
les binaires msguniq / msgfmt / msgmerge (indisponibles sans droits admin).

Usage :
    python tools/i18n_tools.py extract
    python tools/i18n_tools.py compile
"""
from __future__ import annotations

import re
import struct
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
LOCALE_DIR = BASE_DIR / "locale"
LANGUAGES = ["fr", "en"]

SCAN_DIRS = [BASE_DIR / "templates", BASE_DIR / "apps", BASE_DIR / "config"]
SKIP_PARTS = {
    "venv", ".venv", "node_modules", "staticfiles", ".git",
    "__pycache__", "migrations", "locale", "logs", "media",
}

STR_PATTERN = r"""(["'])((?:\\.|(?!\1).)*)\1"""

RE_TRANS_TAG = re.compile(r"\{%\s*(?:trans|translate)\s+" + STR_PATTERN)
RE_UNDERSCORE = re.compile(r"\b_\(\s*" + STR_PATTERN + r"\s*\)")
RE_GETTEXT = re.compile(
    r"\b(?:gettext|gettext_lazy|ugettext|ugettext_lazy)\(\s*" + STR_PATTERN + r"\s*\)"
)
RE_BLOCKTRANS = re.compile(
    r"\{%\s*blocktrans(?:late)?[^%]*%\}(.*?)\{%\s*endblocktrans(?:late)?\s*%\}",
    re.DOTALL,
)
RE_TPL_VAR = re.compile(r"\{\{\s*([a-zA-Z_][\w.]*)\s*\}\}")


def unescape(raw: str) -> str:
    """Convertit une chaine litterale source en texte reel."""
    return (
        raw.replace("\\\\", "\x00")
        .replace('\\"', '"')
        .replace("\\'", "'")
        .replace("\\n", "\n")
        .replace("\\t", "\t")
        .replace("\x00", "\\")
    )


def po_escape(text: str) -> str:
    """Echappe un texte pour l'ecrire dans un fichier .po."""
    return (
        text.replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("\t", "\\t")
        .replace("\n", "\\n")
    )


def iter_source_files():
    for root in SCAN_DIRS:
        if not root.exists():
            continue
        for path in root.rglob("*"):
            if not path.is_file():
                continue
            if path.suffix not in {".html", ".py", ".txt"}:
                continue
            if SKIP_PARTS & set(path.parts):
                continue
            yield path


def extract_from_text(text: str, is_template: bool) -> list[str]:
    found: list[str] = []

    for match in RE_TRANS_TAG.finditer(text):
        found.append(unescape(match.group(2)))
    for match in RE_UNDERSCORE.finditer(text):
        found.append(unescape(match.group(2)))
    for match in RE_GETTEXT.finditer(text):
        found.append(unescape(match.group(2)))

    if is_template:
        for match in RE_BLOCKTRANS.finditer(text):
            body = match.group(1).strip()
            body = RE_TPL_VAR.sub(lambda m: f"%({m.group(1)})s", body)
            if body:
                found.append(body)

    return found


def collect_messages() -> dict[str, list[str]]:
    """Retourne {msgid: [references]}."""
    messages: dict[str, list[str]] = {}
    for path in iter_source_files():
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for msgid in extract_from_text(text, path.suffix == ".html"):
            msgid = msgid.strip()
            if not msgid or msgid.isdigit():
                continue
            ref = path.relative_to(BASE_DIR).as_posix()
            refs = messages.setdefault(msgid, [])
            if ref not in refs:
                refs.append(ref)
    return messages


def parse_po(path: Path) -> dict[str, str]:
    """Lit un .po et retourne {msgid: msgstr} (multi-lignes gerees)."""
    if not path.exists():
        return {}

    entries: dict[str, str] = {}
    current_key: str | None = None
    buffers: dict[str, list[str]] = {"msgid": [], "msgstr": []}

    def flush():
        msgid = "".join(buffers["msgid"])
        msgstr = "".join(buffers["msgstr"])
        if msgid:
            entries[msgid] = msgstr
        buffers["msgid"] = []
        buffers["msgstr"] = []

    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if stripped.startswith("#") or not stripped:
            continue
        if stripped.startswith("msgid "):
            flush()
            current_key = "msgid"
            buffers[current_key].append(unescape(stripped[6:].strip().strip('"')))
        elif stripped.startswith("msgstr "):
            current_key = "msgstr"
            buffers[current_key].append(unescape(stripped[7:].strip().strip('"')))
        elif stripped.startswith('"') and current_key:
            buffers[current_key].append(unescape(stripped.strip('"')))
    flush()
    entries.pop("", None)
    return entries


def write_po(path: Path, lang: str, messages: dict[str, list[str]],
             existing: dict[str, str]) -> tuple[int, int]:
    path.parent.mkdir(parents=True, exist_ok=True)

    lines = [
        '# Traductions IREG (' + lang + ').',
        '# Genere par tools/i18n_tools.py (sans GNU gettext).',
        'msgid ""',
        'msgstr ""',
        '"Project-Id-Version: IREG 1.0\\n"',
        '"MIME-Version: 1.0\\n"',
        '"Content-Type: text/plain; charset=UTF-8\\n"',
        '"Content-Transfer-Encoding: 8bit\\n"',
        f'"Language: {lang}\\n"',
        '"Plural-Forms: nplurals=2; plural=(n > 1);\\n"',
        '',
    ]

    translated = 0
    for msgid in sorted(messages):
        msgstr = existing.get(msgid, "")
        if msgstr:
            translated += 1
        for ref in messages[msgid][:6]:
            lines.append(f"#: {ref}")
        lines.append(f'msgid "{po_escape(msgid)}"')
        lines.append(f'msgstr "{po_escape(msgstr)}"')
        lines.append('')

    path.write_text("\n".join(lines), encoding="utf-8")
    return len(messages), translated


def compile_po(po_path: Path, mo_path: Path) -> int:
    """Compile un .po en .mo (format binaire GNU gettext)."""
    entries = parse_po(po_path)
    catalog = {k: v for k, v in entries.items() if v}

    header = (
        "Project-Id-Version: IREG 1.0\n"
        "MIME-Version: 1.0\n"
        "Content-Type: text/plain; charset=UTF-8\n"
        "Content-Transfer-Encoding: 8bit\n"
        "Plural-Forms: nplurals=2; plural=(n > 1);\n"
    )

    items = [("", header)] + sorted(catalog.items())

    ids = b""
    strs = b""
    offsets = []
    for msgid, msgstr in items:
        id_bytes = msgid.encode("utf-8")
        str_bytes = msgstr.encode("utf-8")
        offsets.append((len(ids), len(id_bytes), len(strs), len(str_bytes)))
        ids += id_bytes + b"\x00"
        strs += str_bytes + b"\x00"

    count = len(items)
    key_start = 7 * 4 + 16 * count
    value_start = key_start + len(ids)

    key_offsets = []
    value_offsets = []
    for id_off, id_len, str_off, str_len in offsets:
        key_offsets += [id_len, id_off + key_start]
        value_offsets += [str_len, str_off + value_start]

    output = struct.pack(
        "Iiiiiii",
        0x950412DE,
        0,
        count,
        7 * 4,
        7 * 4 + count * 8,
        0,
        0,
    )
    output += struct.pack("i" * 2 * count, *key_offsets)
    output += struct.pack("i" * 2 * count, *value_offsets)
    output += ids + strs

    mo_path.parent.mkdir(parents=True, exist_ok=True)
    mo_path.write_bytes(output)
    return len(catalog)


def cmd_extract() -> None:
    messages = collect_messages()
    print(f"{len(messages)} chaines traduisibles detectees.")
    for lang in LANGUAGES:
        po_path = LOCALE_DIR / lang / "LC_MESSAGES" / "django.po"
        existing = parse_po(po_path)
        total, translated = write_po(po_path, lang, messages, existing)
        print(f"  {lang}: {total} chaines ({translated} deja traduites) -> {po_path.relative_to(BASE_DIR)}")


def cmd_apply() -> None:
    """Injecte les traductions du dictionnaire Python dans locale/en/.../django.po."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from i18n_en import TRANSLATIONS

    po_path = LOCALE_DIR / "en" / "LC_MESSAGES" / "django.po"
    if not po_path.exists():
        print("Fichier .po anglais absent : lance d'abord 'extract'.")
        return

    messages = collect_messages()
    existing = parse_po(po_path)

    filled = 0
    for msgid in messages:
        translation = TRANSLATIONS.get(msgid)
        if translation:
            existing[msgid] = translation
            filled += 1

    total, translated = write_po(po_path, "en", messages, existing)
    manquantes = total - translated
    print(f"  en: {translated}/{total} chaines traduites ({manquantes} restantes).")

    inutilisees = [k for k in TRANSLATIONS if k not in messages]
    if inutilisees:
        print(f"  Attention : {len(inutilisees)} entrees du dictionnaire ne correspondent a aucune chaine source.")
        for key in inutilisees[:10]:
            print(f"    - {key[:70]}")


def cmd_missing() -> None:
    """Liste les chaines anglaises encore non traduites."""
    po_path = LOCALE_DIR / "en" / "LC_MESSAGES" / "django.po"
    entries = parse_po(po_path)
    missing = [k for k, v in entries.items() if not v]
    out = LOCALE_DIR.parent / "i18n_missing.txt"
    out.write_text("\n".join(missing), encoding="utf-8")
    print(f"{len(missing)} chaines non traduites -> {out.name}")


def cmd_compile() -> None:
    for lang in LANGUAGES:
        po_path = LOCALE_DIR / lang / "LC_MESSAGES" / "django.po"
        mo_path = po_path.with_suffix(".mo")
        if not po_path.exists():
            print(f"  {lang}: aucun fichier .po, ignore.")
            continue
        count = compile_po(po_path, mo_path)
        print(f"  {lang}: {count} traductions compilees -> {mo_path.relative_to(BASE_DIR)}")


COMMANDS = {
    "extract": cmd_extract,
    "apply": cmd_apply,
    "missing": cmd_missing,
    "compile": cmd_compile,
}


def main() -> int:
    if len(sys.argv) < 2 or sys.argv[1] not in COMMANDS:
        print(__doc__)
        print("Commandes : " + ", ".join(COMMANDS))
        return 1
    COMMANDS[sys.argv[1]]()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
