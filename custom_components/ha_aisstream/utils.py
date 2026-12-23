import re
import unicodedata


def parse_mmsi(raw: str) -> list[str]:
    if not raw:
        return []
    result = []
    for part in raw.split(";"):
        part = part.strip()
        if "=" in part:
            mmsi = part.split("=", 1)[0].strip()
        else:
            mmsi = part
        if mmsi.isdigit():
            result.append(mmsi)
    return result


def parse_mmsi_with_names(raw: str) -> dict[str, str]:
    result = {}
    if not raw:
        return result
    for part in raw.split(";"):
        part = part.strip()
        if "=" in part:
            mmsi, name = part.split("=", 1)
            if mmsi.strip().isdigit():
                result[mmsi.strip()] = name.strip()
        else:
            if part.isdigit():
                result[part] = part
    return result


def slugify(name: str) -> str:
    # Unicode → ASCII (ä → ae, ö → oe, ü → ue, ß → ss)
    name = unicodedata.normalize("NFKD", name)
    name = name.encode("ascii", "ignore").decode("ascii")

    # Kleinbuchstaben
    name = name.lower()

    # Alles außer Buchstaben/Zahlen durch Unterstrich ersetzen
    name = re.sub(r"[^a-z0-9]+", "_", name)

    # Mehrere Unterstriche zu einem machen
    name = re.sub(r"_+", "_", name)

    return name.strip("_")

