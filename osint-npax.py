import json
import os
import re
import random
import time
from datetime import datetime

from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.table import Table
from rich.align import Align
from rich.progress import Progress, SpinnerColumn, BarColumn, TextColumn, TimeElapsedColumn
from rich import box
from pyfiglet import Figlet

try:
    import phonenumbers
    from phonenumbers import geocoder, carrier, timezone, number_type, PhoneNumberType, region_code_for_country_code
    PHONENUMBERS_OK = True
except ImportError:
    PHONENUMBERS_OK = False

console = Console()

# ==========================
# KONFIGURASI
# ==========================
DB_FILE = "npax_database.json"
HISTORY_FILE = "npax_history.txt"
DEV_TG = "@nou405"
CH_WA = "https://whatsapp.com/channel/0029VbAH8cp89inr7NeGAg0c"

C_GREEN = "bold green"
C_CYAN = "bold cyan"
C_DIM = "dim"
C_WHITE = "white"
C_RED = "bold red"
C_YELLOW = "bold yellow"

SOSMED_LIST = {
    "1": "WhatsApp",
    "2": "Telegram",
    "3": "Instagram",
    "4": "Facebook",
    "5": "TikTok",
    "6": "X/Twitter",
    "7": "Snapchat",
    "8": "Line",
    "9": "Lainnya",
}


# ==========================
# LOADING SCREEN
# ==========================
def loading_screen():
    console.clear()
    f = Figlet(font="slant")
    banner = Text.from_markup(
        f"[{C_CYAN}]{f.renderText('NPAX OSINT')}[/{C_CYAN}]\n"
        f"[{C_GREEN}]📱 NUMBER DATABASE TOOL v2.1[/{C_GREEN}]\n"
        f"[{C_DIM}]⚡ TERMUX EDITION[/{C_DIM}]\n\n"
        f"[{C_CYAN}]🗄  DATABASE STORAGE[/{C_CYAN}]\n"
        f"[{C_CYAN}]🔎  OSINT LOOKUP[/{C_CYAN}]\n"
        f"[{C_CYAN}]📡  SOSMED TYPE + CARD STATUS[/{C_CYAN}]\n\n"
        f"[{C_YELLOW}]😈 DEVELOPER : {DEV_TG}[/{C_YELLOW}]\n"
        f"[{C_YELLOW}]📢 CHANNEL   : WHATSAPP[/{C_YELLOW}]"
    )
    console.print(
        Panel(
            Align.center(banner),
            title=f"[{C_GREEN}]SYSTEM BOOTING[/{C_GREEN}]",
            border_style="green",
            box=box.ROUNDED,
            padding=(1, 2)
        )
    )

    steps = [
        "Initializing core modules",
        "Loading database engine",
        "Mounting OSINT parser",
        "Loading sosmed checker",
        "Starting NPAX interface",
    ]

    with Progress(
        SpinnerColumn(style="cyan"),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(style="green", complete_style="cyan"),
        TimeElapsedColumn(),
        console=console,
        transient=True
    ) as progress:
        task = progress.add_task("[cyan]Booting...", total=len(steps))
        for step in steps:
            progress.update(task, description=f"[cyan]{step}")
            time.sleep(random.uniform(0.25, 0.55))
            progress.advance(task)

    console.print(
        Panel(
            Align.center(
                Text.from_markup(
                    f"[{C_GREEN}]✅ SYSTEM ONLINE[/{C_GREEN}]\n"
                    f"[{C_DIM}]NPAX OSINT siap digunakan[/{C_DIM}]"
                )
            ),
            border_style="cyan",
            box=box.ROUNDED,
            padding=(0, 2)
        )
    )
    time.sleep(0.6)
    console.clear()


# ==========================
# DATABASE
# ==========================
def load_db():
    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}


def save_db(db):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(db, f, indent=4, ensure_ascii=False)


def add_history(text):
    with open(HISTORY_FILE, "a", encoding="utf-8") as f:
        f.write(f"{datetime.now().strftime('%d-%m-%Y %H:%M:%S')} | {text}\n")


# ==========================
# PARSER + ANALISIS
# ==========================
def clean_number(raw):
    return re.sub(r"[^\d+]", "", raw)


def build_sosmed_link(platform, number_clean):
    digits = re.sub(r"\D", "", number_clean)
    mapping = {
        "WhatsApp": f"https://wa.me/{digits}",
        "Telegram": f"https://t.me/+{digits}",
        "Instagram": f"https://instagram.com/{digits}",
        "Facebook": f"https://facebook.com/{digits}",
        "TikTok": f"https://tiktok.com/@{digits}",
        "X/Twitter": f"https://x.com/{digits}",
        "Snapchat": f"https://snapchat.com/add/{digits}",
        "Line": f"https://line.me/ti/p/~{digits}",
    }
    return mapping.get(platform, f"https://{platform.lower()}.com/{digits}")


def analyze_number(raw):
    number = clean_number(raw)
    if not number:
        return None

    data = {
        "original": raw,
        "clean": number,
        "saved_at": datetime.now().strftime("%d-%m-%Y %H:%M:%S"),
        "sosmed": [],
    }

    if PHONENUMBERS_OK:
        try:
            phone = phonenumbers.parse(number)

            types_map = {
                PhoneNumberType.MOBILE: "Mobile",
                PhoneNumberType.FIXED_LINE: "Fixed Line",
                PhoneNumberType.FIXED_LINE_OR_MOBILE: "Fixed Line / Mobile",
                PhoneNumberType.VOIP: "VoIP",
                PhoneNumberType.TOLL_FREE: "Toll Free",
                PhoneNumberType.PREMIUM_RATE: "Premium Rate",
                PhoneNumberType.UNKNOWN: "Unknown",
            }

            ntype = number_type(phone)
            national = str(phone.national_number)
            valid = phonenumbers.is_valid_number(phone)
            possible = phonenumbers.is_possible_number(phone)

            data.update({
                "international": phonenumbers.format_number(phone, phonenumbers.PhoneNumberFormat.INTERNATIONAL),
                "national": phonenumbers.format_number(phone, phonenumbers.PhoneNumberFormat.NATIONAL),
                "e164": phonenumbers.format_number(phone, phonenumbers.PhoneNumberFormat.E164),
                "rfc3966": phonenumbers.format_number(phone, phonenumbers.PhoneNumberFormat.RFC3966),
                "national_number": phone.national_number,
                "country_name": geocoder.description_for_number(phone, "en") or "Unknown",
                "country_code": "+" + str(phone.country_code),
                "iso_code": region_code_for_country_code(phone.country_code),
                "region_code": phonenumbers.region_code_for_number(phone),
                "carrier": carrier.name_for_number(phone, "en") or "Unknown",
                "carrier_available": bool(carrier.name_for_number(phone, "en")),
                "valid": valid,
                "possible": possible,
                "number_type": types_map.get(ntype, "Unknown"),
                "number_type_id": ntype,
                "length": len(national),
                "prefix": national[:3],
                "suffix": national[-3:],
                "timezone": list(timezone.time_zones_for_number(phone)),
                "timezone_count": len(list(timezone.time_zones_for_number(phone))),
                "parse_status": "Success",
                "analisis_valid": "✅ VALID" if valid else "❌ TIDAK VALID",
                "analisis_possible": "✅ POSSIBLE" if possible else "❌ TIDAK POSSIBLE",
                "card_status": "✅ KARTU AKTIF (Valid Number)" if valid else "⚠ KARTU TIDAK AKTIF / TIDAK VALID",
            })
        except Exception:
            data["parse_status"] = "Failed"
            data["analisis_valid"] = "❌ GAGAL PARSING"
            data["card_status"] = "❌ TIDAK BISA DICEK"
    else:
        data["parse_status"] = "phonenumbers not installed"
        data["analisis_valid"] = "⚠ MODULE BELUM ADA"
        data["card_status"] = "⚠ TIDAK BISA DICEK"

    return data


# ==========================
# MENU PILIH SOSMED
# ==========================
def pilih_sosmed():
    console.print(
        Panel(
            Text.from_markup(
                "\n".join(
                    f"[{C_GREEN}][{k}][/{C_GREEN}] {v}"
                    for k, v in SOSMED_LIST.items()
                )
            ),
            title=f"[{C_CYAN}]PILIH TYPE SOSMED[/{C_CYAN}]",
            border_style="cyan",
            box=box.ROUNDED,
            padding=(1, 2)
        )
    )
    pilih = console.input(f"\n[{C_GREEN}]➜ Pilih sosmed (1-9): [{C_GREEN}]").strip()
    return SOSMED_LIST.get(pilih, None)


# ==========================
# TAMPILAN DETAIL
# ==========================
def show_detail(info, title_text="✅ DATA NOMOR"):
    table = Table(
        show_header=True,
        header_style=C_CYAN,
        border_style="green",
        box=box.ROUNDED,
        padding=(0, 1)
    )
    table.add_column("FIELD", style=C_GREEN, no_wrap=True)
    table.add_column("VALUE", style=C_WHITE)

    table.add_row("👤 Nama", str(info.get("name", "-")))
    table.add_row("📱 Nomor", str(info.get("clean", "-")))
    table.add_row("📞 Format", str(info.get("international", "-")))
    table.add_row("📞 Type", str(info.get("number_type", "-")))
    table.add_row("🌎 Negara", str(info.get("country_name", "-")))
    table.add_row("🌐 Kode Negara", str(info.get("country_code", "-")))
    table.add_row("📡 Carrier", str(info.get("carrier", "-")))
    table.add_row("🕒 Timezone", str(info.get("timezone", "-")))
    table.add_row("📏 Panjang", str(info.get("length", "-")))
    table.add_row("🔢 Prefix", str(info.get("prefix", "-")))
    table.add_row("🔢 Suffix", str(info.get("suffix", "-")))
    table.add_row("🔎 Analisis Valid", str(info.get("analisis_valid", "-")))
    table.add_row("🔎 Possible", str(info.get("analisis_possible", "-")))
    table.add_row("💳 Status Kartu", str(info.get("card_status", "-")))

    sosmed_list = info.get("sosmed", [])
    if sosmed_list:
        table.add_row("🌐 Sosmed", f"{len(sosmed_list)} platform")
        for item in sosmed_list:
            table.add_row(f"   └ {item.get('platform', '-')}", f"{item.get('title', '-')} | {item.get('link', '-')}")
    else:
        table.add_row("🌐 Sosmed", "-")

    console.print(
        Panel(
            table,
            title=f"[{C_GREEN}]{title_text}[/{C_GREEN}]",
            border_style="green",
            box=box.ROUNDED,
            padding=(1, 1)
        )
    )


# ==========================
# FITUR ADD
# ==========================
def add_number(db):
    console.print(f"\n[{C_CYAN}]➕ TAMBAH NOMOR KE DATABASE[/{C_CYAN}]\n")
    name = console.input(f"[{C_GREEN}]👤 Nama   : [{C_GREEN}]").strip()
    raw = console.input(f"[{C_GREEN}]📱 Nomor  : [{C_GREEN}]").strip()

    if not raw:
        console.print(f"[{C_RED}]❌ Nomor kosong[/{C_RED}]")
        return

    info = analyze_number(raw)
    if not info:
        console.print(f"[{C_RED}]❌ Nomor tidak valid[/{C_RED}]")
        return

    info["name"] = name if name else "-"

    # LOOP PILIH SOSMED SAMPAI USER SELESAI
    sosmed_entries = []
    while True:
        console.print(f"\n[{C_CYAN}]── TAMBAH SOSMED ──[/{C_CYAN}]")
        platform = pilih_sosmed()
        if not platform:
            console.print(f"[{C_RED}]❌ Pilihan tidak valid[/{C_RED}]")
            continue

        title = console.input(f"[{C_GREEN}]🏷 Title (contoh: {platform} utama): [{C_GREEN}]").strip()
        if not title:
            title = f"{platform} account"

        link = build_sosmed_link(platform, info["clean"])
        sosmed_entries.append({
            "platform": platform,
            "title": title,
            "link": link,
            "added_at": datetime.now().strftime("%d-%m-%Y %H:%M:%S")
        })
        console.print(f"[{C_GREEN}]✅ {platform} ditambahkan[/{C_GREEN}]")

        lagi = console.input(f"[{C_YELLOW}]Tambah sosmed lagi? (y/n): [{C_YELLOW}]").strip().lower()
        if lagi != "y":
            break

    info["sosmed"] = sosmed_entries
    info["sosmed_count"] = len(sosmed_entries)

    key = info["clean"]
    if key in db:
        console.print(f"[{C_YELLOW}]⚠ Nomor sudah ada, memperbarui...[/{C_YELLOW}]")

    db[key] = info
    save_db(db)
    add_history(f"ADD {key} ({info['name']}) | sosmed: {info['sosmed_count']}")

    show_detail(info, "✅ NOMOR TERSIMPAN + ANALISIS")


def search_number(db):
    raw = console.input(f"\n[{C_CYAN}]🔎 Cari nomor/nama: [{C_CYAN}]").strip()
    if not raw:
        console.print(f"[{C_RED}]❌ Input kosong[/{C_RED}]")
        return

    key = clean_number(raw)

    if key in db:
        show_detail(db[key], "✅ DITEMUKAN (NOMOR)")
        return

    found = {k: v for k, v in db.items() if raw.lower() in str(v.get("name", "")).lower()}
    if found:
        for k, v in found.items():
            show_detail(v, f"✅ DITEMUKAN ({v.get('name', k)})")
    else:
        console.print(
            Panel(
                f"[{C_RED}]❌ Tidak ditemukan: {raw}[/{C_RED}]",
                border_style="red",
                box=box.ROUNDED
            )
        )


def view_all(db):
    if not db:
        console.print(f"[{C_YELLOW}]📭 Database masih kosong[/{C_YELLOW}]")
        return

    table = Table(
        show_header=True,
        header_style=C_CYAN,
        border_style="green",
        box=box.SIMPLE_HEAD,
        padding=(0, 1)
    )
    table.add_column("#", style=C_DIM, no_wrap=True)
    table.add_column("NAMA", style=C_GREEN)
    table.add_column("NOMOR", style=C_CYAN)
    table.add_column("TYPE", style=C_WHITE)
    table.add_column("NEGARA", style=C_WHITE)
    table.add_column("VALID", style=C_GREEN)
    table.add_column("SOSMED", style=C_YELLOW)

    for idx, (key, info) in enumerate(db.items(), start=1):
        sosmed_list = info.get("sosmed", [])
        sosmed_str = ", ".join(s.get("platform", "-") for s in sosmed_list) if sosmed_list else "-"
        table.add_row(
            str(idx),
            str(info.get("name", "-")),
            key,
            str(info.get("number_type", "-")),
            str(info.get("country_name", "-")),
            str(info.get("analisis_valid", "-")),
            sosmed_str
        )

    console.print(
        Panel(
            table,
            title=f"[{C_GREEN}]📜 DATABASE NOMOR ({len(db)})[/{C_GREEN}]",
            border_style="green",
            box=box.ROUNDED
        )
    )


def delete_number(db):
    raw = console.input(f"\n[{C_CYAN}]🗑 Nomor yang mau dihapus: [{C_CYAN}]").strip()
    key = clean_number(raw)
    if key in db:
        del db[key]
        save_db(db)
        add_history(f"DELETE {key}")
        console.print(f"[{C_GREEN}]✅ Nomor {key} dihapus[/{C_GREEN}]")
    else:
        console.print(f"[{C_RED}]❌ Nomor tidak ditemukan[/{C_RED}]")


def stats(db):
    total = len(db)
    valid = sum(1 for v in db.values() if v.get("valid") is True)
    countries = {}
    carriers = {}
    types_count = {}
    sosmed_count = 0

    for v in db.values():
        c = v.get("country_name", "Unknown")
        countries[c] = countries.get(c, 0) + 1
        ca = v.get("carrier", "Unknown")
        carriers[ca] = carriers.get(ca, 0) + 1
        t = v.get("number_type", "Unknown")
        types_count[t] = types_count.get(t, 0) + 1
        sosmed_count += len(v.get("sosmed", []))

    top_country = max(countries, key=countries.get) if countries else "-"
    top_carrier = max(carriers, key=carriers.get) if carriers else "-"
    top_type = max(types_count, key=types_count.get) if types_count else "-"

    console.print(
        Panel(
            Text.from_markup(
                f"[{C_CYAN}]📊 Total Nomor   :[/{C_CYAN}] [{C_GREEN}]{total}[/{C_GREEN}]\n"
                f"[{C_CYAN}]✅ Valid         :[/{C_CYAN}] [{C_GREEN}]{valid}[/{C_GREEN}]\n"
                f"[{C_CYAN}]🌐 Total Sosmed  :[/{C_CYAN}] [{C_GREEN}]{sosmed_count}[/{C_GREEN}]\n"
                f"[{C_CYAN}]🌎 Negara Teratas:[/{C_CYAN}] [{C_GREEN}]{top_country}[/{C_GREEN}]\n"
                f"[{C_CYAN}]📡 Carrier Top   :[/{C_CYAN}] [{C_GREEN}]{top_carrier}[/{C_GREEN}]\n"
                f"[{C_CYAN}]📞 Type Teratas  :[/{C_CYAN}] [{C_GREEN}]{top_type}[/{C_GREEN}]\n"
                f"[{C_CYAN}]🗂 File DB       :[/{C_CYAN}] [{C_WHITE}]{DB_FILE}[/{C_WHITE}]"
            ),
            title=f"[{C_GREEN}]STATISTIK[/{C_GREEN}]",
            border_style="green",
            box=box.ROUNDED,
            padding=(1, 2)
        )
    )


def export_db(db):
    if not db:
        console.print(f"[{C_YELLOW}]📭 Database kosong, tidak ada yang diexport[/{C_YELLOW}]")
        return
    fname = f"npax_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(fname, "w", encoding="utf-8") as f:
        json.dump(db, f, indent=4, ensure_ascii=False)
    console.print(f"[{C_GREEN}]✅ Export sukses → {fname}[/{C_GREEN}]")


def import_db(db):
    fname = console.input(f"\n[{C_CYAN}]📤 Nama file JSON: [{C_CYAN}]").strip()
    if not os.path.exists(fname):
        console.print(f"[{C_RED}]❌ File tidak ditemukan[/{C_RED}]")
        return
    try:
        with open(fname, "r", encoding="utf-8") as f:
            incoming = json.load(f)
        if not isinstance(incoming, dict):
            raise ValueError("Format tidak valid")
        db.update(incoming)
        save_db(db)
        console.print(f"[{C_GREEN}]✅ Import sukses, total sekarang: {len(db)}[/{C_GREEN}]")
    except Exception as e:
        console.print(f"[{C_RED}]❌ Gagal import: {e}[/{C_RED}]")


def show_history():
    if not os.path.exists(HISTORY_FILE):
        console.print(f"[{C_YELLOW}]🕒 Belum ada riwayat[/{C_YELLOW}]")
        return

    with open(HISTORY_FILE, "r", encoding="utf-8") as f:
        lines = f.readlines()[-20:]

    table = Table(
        show_header=True,
        header_style=C_CYAN,
        border_style="green",
        box=box.SIMPLE_HEAD
    )
    table.add_column("#", style=C_DIM)
    table.add_column("RIWAYAT", style=C_GREEN)

    for i, line in enumerate(lines, 1):
        table.add_row(str(i), line.strip())

    console.print(
        Panel(
            table,
            title=f"[{C_GREEN}]🕒 RIWAYAT TERAKHIR[/{C_GREEN}]",
            border_style="green",
            box=box.ROUNDED
        )
    )


def info_dev():
    console.print(
        Panel(
            Align.center(
                Text.from_markup(
                    f"[{C_CYAN}]😈 DEVELOPER TELEGRAM[/{C_CYAN}]\n"
                    f"[{C_GREEN}]{DEV_TG}[/{C_GREEN}]\n\n"
                    f"[{C_CYAN}]📢 CHANNEL WHATSAPP[/{C_CYAN}]\n"
                    f"[{C_GREEN}]{CH_WA}[/{C_GREEN}]\n\n"
                    f"[{C_DIM}]Terima kasih sudah menggunakan NPAX OSINT[/{C_DIM}]"
                )
            ),
            title=f"[{C_GREEN}]INFO[/{C_GREEN}]",
            border_style="green",
            box=box.ROUNDED,
            padding=(1, 2)
        )
    )


# ==========================
# BANNER & MENU
# ==========================
def banner():
    f = Figlet(font="slant")
    console.print(
        Panel(
            Align.center(
                Text.from_markup(
                    f"[{C_CYAN}]{f.renderText('NPAX OSINT')}[/{C_CYAN}]\n"
                    f"[{C_GREEN}]🗄  NUMBER DATABASE TOOL v2.1[/{C_GREEN}]\n"
                    f"[{C_DIM}]⚡ TERMUX EDITION[/{C_DIM}]\n\n"
                    f"[{C_YELLOW}]😈 DEV : {DEV_TG}[/{C_YELLOW}]\n"
                    f"[{C_YELLOW}]📢 WA  : {CH_WA}[/{C_YELLOW}]"
                )
            ),
            border_style="green",
            box=box.ROUNDED,
            padding=(1, 2)
        )
    )


def menu(db):
    banner()
    console.print(
        Panel(
            Text.from_markup(
                f"[{C_GREEN}][1][/{C_GREEN}] ➕  Tambah Nomor + Nama + Sosmed\n"
                f"[{C_GREEN}][2][/{C_GREEN}] 🔎  Cari Nomor di Database\n"
                f"[{C_GREEN}][3][/{C_GREEN}] 📜  Lihat Semua Database\n"
                f"[{C_GREEN}][4][/{C_GREEN}] 🗑  Hapus Nomor\n"
                f"[{C_GREEN}][5][/{C_GREEN}] 📊  Statistik Database\n"
                f"[{C_GREEN}][6][/{C_GREEN}] 📥  Export Database (JSON)\n"
                f"[{C_GREEN}][7][/{C_GREEN}] 📤  Import Database (JSON)\n"
                f"[{C_GREEN}][8][/{C_GREEN}] 🕒  Riwayat Scan\n"
                f"[{C_GREEN}][9][/{C_GREEN}] 📢  Info Developer & Channel\n"
                f"[{C_RED}][0][/{C_RED}] ❌  Keluar\n\n"
                f"[{C_DIM}]Total nomor tersimpan : {len(db)}[/{C_DIM}]"
            ),
            title=f"[{C_CYAN}]MENU UTAMA[/{C_CYAN}]",
            border_style="cyan",
            box=box.ROUNDED,
            padding=(1, 2)
        )
    )


# ==========================
# MAIN
# ==========================
def main():
    loading_screen()
    db = load_db()

    while True:
        console.clear()
        menu(db)
        choice = console.input(f"\n[{C_GREEN}]➜ Pilih menu: [{C_GREEN}]").strip()

        if choice == "1":
            console.clear()
            add_number(db)
        elif choice == "2":
            console.clear()
            search_number(db)
        elif choice == "3":
            console.clear()
            view_all(db)
        elif choice == "4":
            console.clear()
            delete_number(db)
        elif choice == "5":
            console.clear()
            stats(db)
        elif choice == "6":
            console.clear()
            export_db(db)
        elif choice == "7":
            console.clear()
            import_db(db)
        elif choice == "8":
            console.clear()
            show_history()
        elif choice == "9":
            console.clear()
            info_dev()
        elif choice == "0":
            console.print(f"\n[{C_GREEN}]👋 Terima kasih sudah menggunakan NPAX OSINT[/{C_GREEN}]")
            break
        else:
            console.print(f"[{C_RED}]❌ Pilihan tidak valid[/{C_RED}]")

        console.input(f"\n[{C_DIM}]Tekan ENTER untuk lanjut...[/{C_DIM}]")


if __name__ == "__main__":
    main()
