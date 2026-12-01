import discord
import os
import json
import asyncio
from datetime import datetime
from discord.ext import commands
from discord import app_commands

TOKEN = os.getenv("TOKEN")
intents = discord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents)

MERAH = 0xFF0000
MAROON = 0x8B0000
MERAH_GELAP = 0xB3001B
ROSE = 0xE63946
EMAS = 0xFFD700
PUTIH = 0xFFFFFF
HIJAU = 0x00FF88
BIRU = 0x00AAFF

HARGA_FILE = "harga.json"
PAY_FILE = "pay.json"
VOUCH_FILE = "vouch.json"
STOCK_FILE = "stock.json"
PROMO_FILE = "promo.json"
LEADER_FILE = "leaderboard.json"
TICKET_CHANNEL_ID = 1576024560724217946
ORDER_CHANNEL_ID = 1576024677363748956
TICKET_CATEGORY_ID = 1576023298041585815

# === GAMBAR BARU - UDAH DIGANTI ===
BANNER_URL = "https://raw.githubusercontent.com/storepg961-netizen/pgstore-bot/main/77d670bb-e57f-11e1-b457-90c6bf2ca26d.jpeg"
QRIS_URL = "https://raw.githubusercontent.com/storepg961-netizen/pgstore-bot/main/IMG_7682.jpeg"
# PROJECT BY MIPI STORE - JANGAN DIHAPUS!

async def safe_create(coro_func, nama="channel", retries=3):
    for i in range(retries):
        try:
            result = await coro_func()
            await asyncio.sleep(0.7)
            return result
        except discord.HTTPException as e:
            print(f"[RETRY {i+1}] Gagal bikin {nama}: {e} Code: {e.status}")
            if e.status == 500 or e.status == 429:
                await asyncio.sleep(2 + i*2)
                continue
            return None
        except Exception as e:
            print(f"[ERROR] {nama}: {e}")
            await asyncio.sleep(1)
    print(f"[GAGAL] {nama} gagal setelah {retries}x")
    return None

async def safe_delete(obj):
    try:
        await obj.delete()
        await asyncio.sleep(0.3)
    except: pass

def load_json(file, default):
    try:
        if os.path.exists(file):
            with open(file, "r") as f:
                return json.load(f)
    except: pass
    return default

def save_json(file, data):
    try:
        with open(file, "w") as f: json.dump(data, f, indent=2)
    except: pass

def load_harga():
    d = load_json(HARGA_FILE, {"visend": 145, "vilog": 155})
    if "visend" in d and "vilog" in d: return d
    return {"visend": 145, "vilog": 155}
def save_harga(data): save_json(HARGA_FILE, data)

def load_pay():
    d = load_json(PAY_FILE, None)
    if isinstance(d, dict) and "teks" in d: return d
    return {"teks": "Scan QRIS diatas, lalu kirim bukti pembayaran ke ticket!\n\n⚠️ Pastikan nominal sesuai!\n⚠️ Jangan lupa kirim bukti!", "qris": QRIS_URL}
def save_pay(data): save_json(PAY_FILE, data)

def load_vouch():
    d = load_json(VOUCH_FILE, {"count": 0})
    if isinstance(d, dict) and "count" in d: return d
    return {"count": 0}
def save_vouch(data): save_json(VOUCH_FILE, data)

# === SISTEM BARU MODERN ===
def load_stock(): return load_json(STOCK_FILE, {"visend": 100000, "vilog": 50000})
def save_stock(d): save_json(STOCK_FILE, d)
def load_promo(): return load_json(PROMO_FILE, {"MIPI10": 10, "WELCOME20": 20})
def save_promo(d): save_json(PROMO_FILE, d)
def load_leader(): return load_json(LEADER_FILE, {})
def save_leader(d): save_json(LEADER_FILE, d)
def add_leader(user_id, nominal):
    l = load_leader()
    l[str(user_id)] = l.get(str(user_id), 0) + int(nominal)
    save_leader(l)

def format_rupiah(n):
    try: return f"Rp. {int(n):,}".replace(",", ".")
    except: return f"Rp. {n}"

def hitung_harga(jenis, jumlah, kode_promo=None):
    rates = load_harga()
    rate = rates.get(jenis.lower(), 145)
    total = jumlah * rate
    if kode_promo:
        promo = load_promo()
        if kode_promo.upper() in promo:
            total = int(total * (100 - promo[kode_promo.upper()]) / 100)
    return int(total)

def hitung_diskon(jenis, jumlah, kode_promo=None):
    if not kode_promo: return 0
    rates = load_harga()
    promo = load_promo()
    if kode_promo.upper() not in promo: return 0
    return int(jumlah * rates.get(jenis.lower(), 145) * promo[kode_promo.upper()] / 100)

def progress_bar(persen):
    persen = max(0, min(100, persen))
    isi = int(persen / 10)
    return "🟩" * isi + "⬜" * (10 - isi) + f" {persen}%"

def buat_embed_pricelist():
    rates = load_harga()
    stock = load_stock()
    desc = (
        "### 💎 PG STORE — ROBUX MURAH & AMAN\n"
        f"> **STOK LIVE:** 📦 VISEND **{stock['visend']:,}** {progress_bar(min(100, stock['visend']//1000))}\n"
        f"> **STOK LIVE:** 📦 VILOG **{stock['vilog']:,}** {progress_bar(min(100, stock['vilog']//1000))}\n\n"
        "📦  **VISEND**  •  Bebas Berapa Pun\n"
        f">  Rate :  **Rp {rates['visend']} / Robux**\n"
        f">  100 ─ {format_rupiah(100 * rates['visend'])}  •  250 ─ {format_rupiah(250 * rates['visend'])}\n"
        f">  500 ─ {format_rupiah(500 * rates['visend'])}  •  777 ─ {format_rupiah(777 * rates['visend'])}\n"
        f">  1.000 ─ {format_rupiah(1000 * rates['visend'])}  •  2.000 ─ {format_rupiah(2000 * rates['visend'])}\n"
        f">  5.000 ─ {format_rupiah(5000 * rates['visend'])}  •  10.000 ─ {format_rupiah(10000 * rates['visend'])}\n\n"
        "📦  **VILOG**  •  Minimal 500 Robux\n"
        f">  Rate :  **Rp {rates['vilog']} / Robux**\n"
        f">  500 ─ {format_rupiah(500 * rates['vilog'])}  •  777 ─ {format_rupiah(777 * rates['vilog'])}\n"
        f">  1.000 ─ {format_rupiah(1000 * rates['vilog'])}  •  2.000 ─ {format_rupiah(2000 * rates['vilog'])}\n"
        f">  5.000 ─ {format_rupiah(5000 * rates['vilog'])}  •  10.000 ─ {format_rupiah(10000 * rates['vilog'])}\n\n"
        "🎁 **PROMO AKTIF:** `MIPI10` = Diskon 10% • `WELCOME20` = Diskon 20%\n"
        "🧮 Klik kalkulator di bawah! Bisa masukin kode promo langsung!"
    )
    embed = discord.Embed(title="📋  PRICELIST  •  PG STORE V2", description=desc, color=MERAH)
    embed.set_image(url=BANNER_URL)
    embed.set_thumbnail(url=BANNER_URL)
    embed.set_footer(text="PG STORE V2  •  Project by Mipi Store")
    embed.timestamp = datetime.now()
    return embed

def buat_embed_pay():
    data = load_pay()
    desc = (
        "### 💳 PEMBAYARAN — QRIS ONLY\n"
        f"{data['teks']}\n\n"
        "✅ **CARA BAYAR:**\n"
        "> 1. Scan QR di bawah\n"
        "> 2. Nominal harus PAS (jangan dibulatkan)\n"
        "> 3. Screenshot bukti & kirim ke ticket\n\n"
        "⚠️ Pastikan nominal sesuai\n"
        "⚠️ Kirim bukti ke ticket setelah bayar"
    )
    embed = discord.Embed(title="💳  PEMBAYARAN  •  PG STORE V2", description=desc, color=HIJAU)
    if data['qris'] and data['qris'].startswith("http"):
        embed.set_image(url=data['qris'])
    embed.set_footer(text="PG STORE V2  •  QRIS atas nama CUAK STORE  •  Project by Mipi Store")
    embed.timestamp = datetime.now()
    return embed

def buat_embed_vouch(ticket_id, nominal, seller, buyer, handled, paket, rating=0, komentar="Belum ada rating", buyer_avatar=None, buyer_name=None):
    stars = "⭐" * rating if rating > 0 else "— Belum dirating —"
    tanggal = datetime.now().strftime("%d %b %Y").upper()
    desc = (
        f"👤 **Pembeli:**\n{buyer}\n\n"
        f"📦 **Produk:**\n{paket} - {format_rupiah(nominal)}\n\n"
        f"⭐ **Rating:**\n{stars} ({rating}/5)\n\n"
        f"📅 **Tanggal:**\n{tanggal}\n\n"
        f"💬 **Ulasan & Review:**\n\"{komentar}\""
    )
    embed = discord.Embed(title="⭐  TESTIMONI PEMBELI — PG STORE", description=desc, color=MERAH)
    if buyer_avatar:
        embed.set_thumbnail(url=buyer_avatar)
        embed.set_author(name=buyer_name or "Pembeli PG STORE", icon_url=buyer_avatar)
    else:
        embed.set_thumbnail(url=BANNER_URL)
    embed.set_footer(text=f"PG STORE  •  Vouch #{ticket_id}  •  Project by Mipi Store")
    return embed

ROLES = [
    ("👑 OWNER | PG STORE", MERAH, discord.Permissions(administrator=True)),
    ("🛡️ CO-OWNER | PG STORE", MAROON, discord.Permissions(administrator=True)),
    ("💎 ADMIN | PG STORE", MERAH_GELAP, discord.Permissions(manage_channels=True, manage_messages=True, kick_members=True)),
    ("✨ STAFF | PG STORE", ROSE, discord.Permissions(manage_messages=True)),
    ("👑 VIP BUYER | PG STORE", EMAS, discord.Permissions(send_messages=True)),
    ("🤍 MEMBER | PG STORE", PUTIH, discord.Permissions(send_messages=True)),
]

@bot.event
async def on_ready():
    try:
        bot.add_view(VerifyView())
        bot.add_view(TicketVisendView())
        bot.add_view(TicketVilogView())
        bot.add_view(TicketGabungView())
        bot.add_view(PricelistView())
        bot.add_view(AdminHargaView())
        bot.add_view(AdminPayView())
        bot.add_view(AdminModernView())
        await bot.tree.sync()
        print(f"LOGIN {bot.user} - PG STORE V2 AKTIF! Project by Mipi Store")
    except Exception as e:
        print(f"on_ready error: {e}")

@bot.tree.error
async def on_app_command_error(interaction: discord.Interaction, error):
    print(f"COMMAND ERROR: {error}")
    try:
        msg = "❌ Bot kena error Discord (500 / Timeout), coba lagi 5 detik!"
        if interaction.response.is_done():
            await interaction.followup.send(msg, ephemeral=True)
        else:
            await interaction.response.send_message(msg, ephemeral=True)
    except: pass

@bot.tree.command(name="fix_izin", description="Benerin izin bot biar bisa kirim panel")
@app_commands.checks.has_permissions(administrator=True)
async def fix_izin(interaction: discord.Interaction):
    await interaction.response.defer(ephemeral=True)
    try:
        guild = interaction.guild
        bot_member = guild.me
        count = 0
        for ch in guild.channels:
            try:
                await ch.set_permissions(bot_member, read_messages=True, send_messages=True, embed_links=True, attach_files=True, manage_messages=True, manage_channels=True)
                count += 1
            except: pass
        await interaction.followup.send(f"✅ BERES! {count} channel udah dikasih izin ke bot!", ephemeral=True)
    except Exception as e:
        await interaction.followup.send(f"❌ Error: {e}", ephemeral=True)

# === COMMAND MODERN BARU ===
@bot.tree.command(name="set_stock", description="Set stock robux (Admin)")
@app_commands.describe(jenis="visend / vilog", jumlah="Jumlah stock baru")
@app_commands.checks.has_permissions(administrator=True)
async def set_stock(interaction: discord.Interaction, jenis: str, jumlah: int):
    s = load_stock(); s[jenis.lower()] = jumlah; save_stock(s)
    await interaction.response.send_message(f"✅ Stock **{jenis.upper()}** jadi **{jumlah:,} Robux**!", ephemeral=True)

@bot.tree.command(name="add_promo", description="Bikin kode promo baru (Admin)")
@app_commands.describe(kode="Contoh MIPI50", diskon="Diskon persen, contoh 50")
@app_commands.checks.has_permissions(administrator=True)
async def add_promo(interaction: discord.Interaction, kode: str, diskon: int):
    p = load_promo(); p[kode.upper()] = diskon; save_promo(p)
    await interaction.response.send_message(f"✅ Promo **{kode.upper()}** dibuat! Diskon **{diskon}%**!", ephemeral=True)

@bot.tree.command(name="top_buyer", description="Liat Top Buyer PG STORE")
async def top_buyer(interaction: discord.Interaction):
    leader = load_leader()
    if not leader:
        await interaction.response.send_message("🏆 Belum ada Top Buyer! Jadilah yang pertama!", ephemeral=True); return
    sorted_leader = sorted(leader.items(), key=lambda x: x[1], reverse=True)[:5]
    teks = "🏆 **TOP 5 BUYER PG STORE**\n\n"
    for i, (uid, total) in enumerate(sorted_leader, 1):
        teks += f"{i}. <@{uid}> — **{format_rupiah(total)}**\n"
    await interaction.response.send_message(teks, ephemeral=True)

@bot.tree.command(name="dashboard", description="Dashboard toko - omset, stock, vouch (Admin)")
@app_commands.checks.has_permissions(administrator=True)
async def dashboard(interaction: discord.Interaction):
    stock = load_stock(); leader = load_leader(); v = load_vouch()
    total_omset = sum(leader.values())
    desc = f"### 📊 DASHBOARD PG STORE V2\n> **Total Omset:** {format_rupiah(total_omset)}\n> **Total Vouch:** {v['count']} vouch\n> **Total Buyer:** {len(leader)} orang\n> **Stock VISEND:** {stock['visend']:,} Robux\n> **Stock VILOG:** {stock['vilog']:,} Robux\n> **Promo Aktif:** {', '.join(load_promo().keys())}"
    embed = discord.Embed(title="📊 DASHBOARD • PG STORE", description=desc, color=BIRU)
    embed.set_footer(text="PG STORE V2 • Project by Mipi Store")
    await interaction.response.send_message(embed=embed, ephemeral=True)

@bot.tree.command(name="setup", description="Setup Full PG STORE")
@app_commands.checks.has_permissions(administrator=True)
async def setup(interaction: discord.Interaction):
    await interaction.response.defer(ephemeral=True)
    try:
        guild = interaction.guild
        bot_member = guild.me
        created = {}
        for name, color, perm in ROLES:
            role = discord.utils.get(guild.roles, name=name)
            if not role:
                role = await safe_create(lambda n=name, c=color, p=perm: guild.create_role(name=n, colour=discord.Colour(c), permissions=p, hoist=True), nama=f"Role {name}")
            if role: created[name] = role
            await asyncio.sleep(0.3)
        member_role = created.get("🤍 MEMBER | PG STORE")
        admin_role = created.get("💎 ADMIN | PG STORE")
        staff_role = created.get("✨ STAFF | PG STORE")
        if not member_role:
            await interaction.followup.send("❌ Gagal bikin role! Coba /setup lagi 1 menit!", ephemeral=True)
            return
        for cat_name in ["🔴 PG STORE", "PG STORE"]:
            old_cat = discord.utils.get(guild.categories, name=cat_name)
            if old_cat:
                for ch in list(old_cat.channels):
                    await safe_delete(ch)
                await safe_delete(old_cat)
        async def buat_kategori(nama):
            cat = discord.utils.get(guild.categories, name=nama)
            if not cat:
                cat = await safe_create(lambda: guild.create_category(nama), nama=f"Kategori {nama}")
            return cat
        async def buat_text(cat, nama, overwrites=None):
            if not cat: return None
            ch = discord.utils.get(guild.text_channels, name=nama)
            if not ch:
                ch = await safe_create(lambda: guild.create_text_channel(nama, category=cat, overwrites=overwrites), nama=nama)
            return ch
        async def buat_voice(cat, nama, overwrites=None):
            if not cat: return None
            ch = discord.utils.get(guild.voice_channels, name=nama)
            if not ch:
                ch = await safe_create(lambda: guild.create_voice_channel(nama, category=cat, overwrites=overwrites), nama=nama)
            return ch
        bot_allow = discord.PermissionOverwrite(read_messages=True, send_messages=True, embed_links=True, attach_files=True, manage_messages=True)
        member_only = {guild.default_role: discord.PermissionOverwrite(read_messages=False), member_role: discord.PermissionOverwrite(read_messages=True, send_messages=True), bot_member: bot_allow}
        all_read = {guild.default_role: discord.PermissionOverwrite(read_messages=True, send_messages=False), bot_member: bot_allow}
        staff_only = {guild.default_role: discord.PermissionOverwrite(read_messages=False), staff_role: discord.PermissionOverwrite(read_messages=True, send_messages=True), admin_role: discord.PermissionOverwrite(read_messages=True, send_messages=True), bot_member: bot_allow}
        admin_only = {guild.default_role: discord.PermissionOverwrite(read_messages=False), admin_role: discord.PermissionOverwrite(read_messages=True, send_messages=True), bot_member: bot_allow}
        cat1 = await buat_kategori("⊱ ────── { ENTRANCE } ────── ⊰")
        await buat_text(cat1, "✅┃verifikasi", all_read)
        await buat_text(cat1, "🎙️┃welcome", all_read)
        await buat_text(cat1, "📚┃rules", all_read)
        await buat_text(cat1, "📣┃announcement", all_read)
        await buat_text(cat1, "🛫┃goodbye", all_read)
        cat2 = await buat_kategori("⊱ ────── { PG STORE AREA } ────── ⊰")
        await buat_text(cat2, "💸┃list-harga", member_only)
        await buat_text(cat2, "💳┃pembayaran-pay", member_only)
        await buat_text(cat2, "⭐┃testimoni", member_only)
        await buat_text(cat2, "🌟┃vouch", member_only)
        cat3 = await buat_kategori("⊱ ────── { ORDER AREA } ────── ⊰")
        await buat_text(cat3, "🎫┃ticket", member_only)
        await buat_text(cat3, "📝┃log-order", member_only)
        await buat_text(cat3, "🎫┃beli-disini", member_only)
        cat4 = await buat_kategori("⊱ ────── { GENERAL AREA } ────── ⊰")
        await buat_text(cat4, "💬┃chatroom", member_only)
        await buat_text(cat4, "🤖┃play-bot", member_only)
        await buat_text(cat4, "🐱┃owo-bot", member_only)
        await buat_text(cat4, "🎰┃casino-bot", member_only)
        cat5 = await buat_kategori("⊱ ────── { STAFF AREA } ────── ⊰")
        await buat_text(cat5, "🔒┃staff-chat", staff_only)
        await buat_text(cat5, "⚙️┃admin-harga", admin_only)
        await buat_text(cat5, "⚙️┃admin-pay", admin_only)
        cat6 = await buat_kategori("⊱ ────── { VOICE AREA } ────── ⊰")
        await buat_voice(cat6, "🎧┃ngobrol-santai", member_only)
        await buat_voice(cat6, "🎮┃mabar", member_only)
        await interaction.followup.send("✅ SETUP BERHASIL! 6 Kategori + 21 Channel udah jadi!", ephemeral=True)
    except discord.HTTPException as e:
        try: await interaction.followup.send(f"❌ Discord error {e.status}, tunggu 1 menit terus /setup lagi!", ephemeral=True)
        except: pass
    except Exception as e:
        print(f"SETUP ERROR: {e}")
        try: await interaction.followup.send(f"❌ Error: {e}, coba /setup lagi!", ephemeral=True)
        except: pass

@bot.tree.command(name="hitung", description="Hitung harga robux berapa pun!")
@app_commands.describe(jenis="visend / vilog", jumlah="Jumlah Robux, misal 250")
async def hitung(interaction: discord.Interaction, jenis: str, jumlah: int):
    try:
        jenis = jenis.lower()
        if jenis not in ["visend", "vilog"]:
            await interaction.response.send_message("❌ Jenis harus `visend` atau `vilog`!", ephemeral=True); return
        if jumlah <= 0:
            await interaction.response.send_message("❌ Jumlah harus lebih dari 0!", ephemeral=True); return
        if jenis == "vilog" and jumlah < 500:
            await interaction.response.send_message("❌ VILOG minimal 500 Robux!", ephemeral=True); return
        harga = hitung_harga(jenis, jumlah)
        rates = load_harga()
        desc = (
            "━━━━━━━━━━━━━━━━━━━━━━\n"
            f"  **{jenis.upper()}  —  {jumlah} ROBUX**\n"
            "━━━━━━━━━━━━━━━━━━━━━━\n\n"
            f"**Rate**\n>  Rp {rates[jenis]} / Robux\n\n"
            f"**Total Bayar**\n>  **{format_rupiah(harga)}**\n\n"
            "━━━━━━━━━━━━━━━━━━━━━━\n"
            "Klik 🎫 di #open • ticket buat order!\n"
            "━━━━━━━━━━━━━━━━━━━━━━"
        )
        embed = discord.Embed(title="🧮  HITUNG HARGA  •  PG STORE", description=desc, color=MERAH)
        embed.set_footer(text="PG STORE  •  Project by Mipi Store")
        await interaction.response.send_message(embed=embed)
    except Exception as e:
        print(f"hitung error: {e}")

class VerifyView(discord.ui.View):
    def __init__(self): super().__init__(timeout=None)
    @discord.ui.button(label="✅  VERIFIKASI", style=discord.ButtonStyle.danger, custom_id="verify_pg")
    async def verify(self, interaction: discord.Interaction, button: discord.ui.Button):
        try:
            role = discord.utils.get(interaction.guild.roles, name="🤍 MEMBER | PG STORE")
            if not role:
                await interaction.response.send_message("❌ Role Member belum ada! Admin /setup dulu!", ephemeral=True); return
            if role in interaction.user.roles:
                await interaction.response.send_message("❌ Kamu udah verifikasi!", ephemeral=True); return
            await interaction.user.add_roles(role)
            await interaction.response.send_message("✅ VERIFIKASI BERHASIL!", ephemeral=True)
        except Exception as e:
            print(f"verify error: {e}")
            try: await interaction.response.send_message("❌ Discord error, coba lagi!", ephemeral=True)
            except: pass

class KomentarDMModal(discord.ui.Modal, title="💬 Komentar Vouch"):
    def __init__(self, rating, buyer_id, nominal, paket, seller_name):
        super().__init__()
        self.rating_val = rating
        self.buyer_id = buyer_id
        self.nominal = nominal
        self.paket = paket
        self.seller_name = seller_name
    komentar = discord.ui.TextInput(label="Komentar kamu", placeholder="Cepat dan amanah!", max_length=100)
    async def on_submit(self, interaction: discord.Interaction):
        try:
            ch = None
            for c in interaction.client.get_all_channels():
                if hasattr(c, 'name') and 'vouch' in c.name:
                    ch = c; break
            v = load_vouch()
            v["count"] += 1
            save_vouch(v)
            ticket_id = v["count"]
            buyer = f"<@{self.buyer_id}>"
            buyer_user = interaction.client.get_user(self.buyer_id) or interaction.user
            buyer_avatar = buyer_user.display_avatar.url if buyer_user else None
            buyer_name = buyer_user.display_name if buyer_user else "Pembeli"
            embed = buat_embed_vouch(ticket_id, self.nominal, self.seller_name, buyer, self.seller_name, self.paket, self.rating_val, self.komentar.value, buyer_avatar=buyer_avatar, buyer_name=buyer_name)
            if ch:
                await ch.send(embed=embed)
            await interaction.response.send_message(f"✅ Makasih udah vouch! ⭐ {self.rating_val}\nVouch kamu udah ke-post di #vouch!", ephemeral=True)
        except Exception as e:
            print(f"vouch modal error: {e}")

class RatingDMView(discord.ui.View):
    def __init__(self, buyer_id, nominal, paket, seller_name):
        super().__init__(timeout=None)
        self.buyer_id = buyer_id
        self.nominal = nominal
        self.paket = paket
        self.seller_name = seller_name
    @discord.ui.button(label="⭐ 1", style=discord.ButtonStyle.secondary, custom_id="dm_vouch_1")
    async def s1(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(KomentarDMModal(1, self.buyer_id, self.nominal, self.paket, self.seller_name))
    @discord.ui.button(label="⭐ 2", style=discord.ButtonStyle.secondary, custom_id="dm_vouch_2")
    async def s2(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(KomentarDMModal(2, self.buyer_id, self.nominal, self.paket, self.seller_name))
    @discord.ui.button(label="⭐ 3", style=discord.ButtonStyle.secondary, custom_id="dm_vouch_3")
    async def s3(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(KomentarDMModal(3, self.buyer_id, self.nominal, self.paket, self.seller_name))
    @discord.ui.button(label="⭐ 4", style=discord.ButtonStyle.secondary, custom_id="dm_vouch_4")
    async def s4(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(KomentarDMModal(4, self.buyer_id, self.nominal, self.paket, self.seller_name))
    @discord.ui.button(label="⭐ 5", style=discord.ButtonStyle.danger, custom_id="dm_vouch_5")
    async def s5(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(KomentarDMModal(5, self.buyer_id, self.nominal, self.paket, self.seller_name))

class SelesaiOrderView(discord.ui.View):
    def __init__(self, buyer_id, nominal, paket):
        super().__init__(timeout=None)
        self.buyer_id = buyer_id
        self.nominal = nominal
        self.paket = paket
    def is_admin(self, interaction: discord.Interaction):
        return interaction.user.guild_permissions.administrator
    @discord.ui.button(label="🔄  PROSES", style=discord.ButtonStyle.primary, custom_id="ticket_proses")
    async def proses(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not self.is_admin(interaction):
            await interaction.response.send_message("❌ Cuma Admin yang bisa pencet tombol ini!", ephemeral=True); return
        try:
            buyer = interaction.guild.get_member(self.buyer_id)
            mention = buyer.mention if buyer else "Buyer"
            embed = discord.Embed(title="🔄  ROBUX LAGI DIPROSES  •  PG STORE", description=f"Halo {mention}!\n\nRobux kamu **{self.paket}** lagi diproses sama admin {interaction.user.mention} ya!\n\nMohon tunggu, robux nya belum masuk, lagi di proses 🙏\n\n**Total:** {format_rupiah(self.nominal)}", color=EMAS)
            embed.set_footer(text="PG STORE  •  Project by Mipi Store")
            await interaction.response.send_message(embed=embed)
        except Exception as e:
            print(f"proses error: {e}")
    @discord.ui.button(label="✅  DONE", style=discord.ButtonStyle.success, custom_id="ticket_done")
    async def selesai(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not self.is_admin(interaction):
            await interaction.response.send_message("❌ Cuma Admin yang bisa pencet tombol ini!", ephemeral=True); return
        try:
            buyer = interaction.guild.get_member(self.buyer_id)
            if not buyer:
                await interaction.response.send_message("❌ Buyer gak ketemu!", ephemeral=True); return
            try:
                # === MODERN: KURANGIN STOCK + TAMBAH LEADERBOARD OTOMATIS ===
                try:
                    jumlah_robux = int(''.join(filter(str.isdigit, self.paket.split('-')[-1]))) if '-' in self.paket else 0
                    jenis = "visend" if "VISEND" in self.paket.upper() else "vilog"
                    st = load_stock()
                    st[jenis] = max(0, st.get(jenis, 0) - jumlah_robux)
                    save_stock(st)
                    add_leader(self.buyer_id, self.nominal)
                except: pass
                embed_done = discord.Embed(title="✅  ROBUX SUDAH MASUK!  •  PG STORE", description=f"Halo {buyer.mention}!\n\nRobux kamu **{self.paket}** sudah masuk ke akun kamu! 🎉\n\nSilahkan cek akun Roblox kamu sekarang!\n\n**Total:** {format_rupiah(self.nominal)}", color=EMAS)
                embed_done.set_footer(text="PG STORE  •  Project by Mipi Store")
                await interaction.channel.send(embed=embed_done)
                desc_dm = ("━━━━━━━━━━━━━━━━━━━━━━\n" f"  **HALO {buyer.name.upper()}!**\n" "━━━━━━━━━━━━━━━━━━━━━━\n\n" "Robux kamu sudah masuk! 🎉\n\n" "**Paket**\n" f">  {self.paket}\n\n" "**Total**\n" f">  {format_rupiah(self.nominal)}\n\n" "━━━━━━━━━━━━━━━━━━━━━━\n" "Boleh minta tolong kasih rating?\n" "Rating kamu sangat berarti buat toko ini ⭐\n" "━━━━━━━━━━━━━━━━━━━━━━")
                embed_dm = discord.Embed(title="🎉  ORDER SELESAI  •  PG STORE", description=desc_dm, color=EMAS)
                embed_dm.set_footer(text="PG STORE  •  Project by Mipi Store")
                await buyer.send(embed=embed_dm, view=RatingDMView(self.buyer_id, self.nominal, self.paket, interaction.user.mention))
                await interaction.response.send_message(f"✅ DONE! Robux udah masuk, DM Vouch udah dikirim ke {buyer.mention}! Ticket auto ke-close 5 detik lagi...", ephemeral=True)
                await asyncio.sleep(5)
                await safe_delete(interaction.channel)
            except:
                await interaction.response.send_message("❌ DM buyer ke-lock! Suruh dia buka DM dulu!", ephemeral=True)
        except Exception as e:
            print(f"selesai error: {e}")
    @discord.ui.button(label="🔒  CLOSE", style=discord.ButtonStyle.secondary, custom_id="close_ticket_pg2")
    async def close(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not self.is_admin(interaction):
            await interaction.response.send_message("❌ Cuma Admin yang bisa nutup ticket!", ephemeral=True); return
        try:
            await interaction.response.send_message("🔒 Ticket ditutup dalam 3 detik...", ephemeral=True)
            await asyncio.sleep(3)
            await safe_delete(interaction.channel)
        except: pass

class OrderVisendModal(discord.ui.Modal, title="📦 ORDER VISEND"):
    username = discord.ui.TextInput(label="Username", placeholder="username_roblox_kamu", max_length=30)
    nickname = discord.ui.TextInput(label="Nickname", placeholder="nickname / display name roblox kamu", max_length=30)
    jumlah = discord.ui.TextInput(label="Order", placeholder="Mau order berapa Robux? Contoh: 250", max_length=10)
    promo = discord.ui.TextInput(label="Kode Promo (opsional)", placeholder="MIPI10 / kosongin aja", required=False, max_length=20)
    async def on_submit(self, interaction: discord.Interaction):
        try:
            jum = int(self.jumlah.value.strip())
            j = "visend"
            kode = self.promo.value.strip() if self.promo.value else None
            harga = hitung_harga(j, jum, kode)
            diskon = hitung_diskon(j, jum, kode)
            pay = load_pay()
            qris_link = pay.get("qris", "")
            guild = interaction.guild
            overwrites = {guild.default_role: discord.PermissionOverwrite(read_messages=False), interaction.user: discord.PermissionOverwrite(read_messages=True, send_messages=True), guild.me: discord.PermissionOverwrite(read_messages=True, send_messages=True)}
            kategori = guild.get_channel(TICKET_CATEGORY_ID)
            ch = await safe_create(lambda: guild.create_text_channel(f"📦┃visend-{interaction.user.name}", category=kategori, overwrites=overwrites), nama="ticket")
            if not ch:
                await interaction.response.send_message("❌ Discord lagi error 500, coba order lagi 10 detik!", ephemeral=True); return
            promo_teks = f"\n**Diskon ({kode.upper()})**\n>  -{format_rupiah(diskon)}\n" if diskon > 0 else ""
            desc = ("━━━━━━━━━━━━━━━━━━━━━━\n" f"  **HALO {interaction.user.name.upper()}**\n" "━━━━━━━━━━━━━━━━━━━━━━\n\n" "**Username**\n" f">  {self.username.value}\n\n" "**Nickname**\n" f">  {self.nickname.value}\n\n" "**Order**\n" f">  📦 VISEND - {jum} Robux\n" f"{promo_teks}\n" "**Total Bayar**\n" f">  **{format_rupiah(harga)}**\n\n" "━━━━━━━━━━━━━━━━━━━━━━\n" "📸 **SCAN QR DI BAWAH INI BUAT BAYAR**\n" "Kirim bukti pembayaran disini.\n" "Admin akan segera memproses order kamu.\n" "━━━━━━━━━━━━━━━━━━━━━━")
            embed = discord.Embed(title="📦  TICKET VISEND  •  PG STORE V2", description=desc, color=MERAH)
            if qris_link and qris_link.startswith("http"):
                embed.set_image(url=qris_link)
            embed.set_footer(text="PG STORE V2  •  Project by Mipi Store")
            await ch.send(embed=embed, view=SelesaiOrderView(interaction.user.id, harga, f"VISEND - {jum} Robux"))
            try:
                order_ch = guild.get_channel(ORDER_CHANNEL_ID)
                if order_ch:
                    notif = discord.Embed(title="🛒  ORDER BARU MASUK!  •  VISEND", description=f"**Buyer:** {interaction.user.mention}\n**Username:** {self.username.value}\n**Nickname:** {self.nickname.value}\n**Order:** {jum} Robux\n**Total:** **{format_rupiah(harga)}**\n**Ticket:** {ch.mention}", color=MERAH)
                    notif.set_footer(text="PG STORE • Project by Mipi Store • Cek ticket nya sekarang!")
                    await order_ch.send(embed=notif)
            except Exception as e: print(f"notif order error: {e}")
            await interaction.response.send_message(f"✅ Ticket VISEND dibuat: {ch.mention}\n**Total: {format_rupiah(harga)}**", ephemeral=True)
        except ValueError:
            try: await interaction.response.send_message("❌ Order harus angka! Contoh: 250", ephemeral=True)
            except: pass

class OrderVilogModal(discord.ui.Modal, title="📦 ORDER VILOG"):
    username = discord.ui.TextInput(label="Username", placeholder="username_roblox_kamu", max_length=30)
    jumlah = discord.ui.TextInput(label="Order", placeholder="Mau order berapa Robux? Min. 500", max_length=10)
    promo = discord.ui.TextInput(label="Kode Promo (opsional)", placeholder="MIPI10 / kosongin aja", required=False, max_length=20)
    async def on_submit(self, interaction: discord.Interaction):
        try:
            jum = int(self.jumlah.value.strip())
            j = "vilog"
            if jum < 500:
                await interaction.response.send_message("❌ VILOG minimal 500 Robux!", ephemeral=True); return
            kode = self.promo.value.strip() if self.promo.value else None
            harga = hitung_harga(j, jum, kode)
            diskon = hitung_diskon(j, jum, kode)
            pay = load_pay()
            qris_link = pay.get("qris", "")
            guild = interaction.guild
            overwrites = {guild.default_role: discord.PermissionOverwrite(read_messages=False), interaction.user: discord.PermissionOverwrite(read_messages=True, send_messages=True), guild.me: discord.PermissionOverwrite(read_messages=True, send_messages=True)}
            kategori = guild.get_channel(TICKET_CATEGORY_ID)
            ch = await safe_create(lambda: guild.create_text_channel(f"📦┃vilog-{interaction.user.name}", category=kategori, overwrites=overwrites), nama="ticket")
            if not ch:
                await interaction.response.send_message("❌ Discord lagi error 500, coba order lagi 10 detik!", ephemeral=True); return
            promo_teks = f"\n**Diskon ({kode.upper()})**\n>  -{format_rupiah(diskon)}\n" if diskon > 0 else ""
            desc = ("━━━━━━━━━━━━━━━━━━━━━━\n" f"  **HALO {interaction.user.name.upper()}**\n" "━━━━━━━━━━━━━━━━━━━━━━\n\n" "**Username**\n" f">  {self.username.value}\n\n" "**Order**\n" f">  📦 VILOG - {jum} Robux\n" f"{promo_teks}\n" "**Total Bayar**\n" f">  **{format_rupiah(harga)}**\n\n" "━━━━━━━━━━━━━━━━━━━━━━\n" "📸 **SCAN QR DI BAWAH INI BUAT BAYAR**\n" "Kirim bukti pembayaran disini.\n" "Admin akan segera memproses order kamu.\n" "━━━━━━━━━━━━━━━━━━━━━━")
            embed = discord.Embed(title="📦  TICKET VILOG  •  PG STORE V2", description=desc, color=MERAH)
            if qris_link and qris_link.startswith("http"):
                embed.set_image(url=qris_link)
            embed.set_footer(text="PG STORE V2  •  Project by Mipi Store")
            await ch.send(embed=embed, view=SelesaiOrderView(interaction.user.id, harga, f"VILOG - {jum} Robux"))
            await ch.send("━━━━━━━━━━━━━━━━━━━━━━\n⚠️  **KHUSUS VILOG - BACA DULU!**\n━━━━━━━━━━━━━━━━━━━━━━\n\n" f"Halo {interaction.user.mention}!\n\n" "Karena kamu order **VILOG**, admin perlu login ke akun kamu.\n\n" "**CARA AMAN NYA:**\n" "1. Jangan kirim password asli kamu disini!\n" "2. Ganti dulu ke password sementara\n" "3. Kirim password sementara itu ke admin yang handle ticket ini (via DM / chat sini)\n" "4. Setelah order selesai, langsung ganti lagi password kamu ke yang asli!\n\n" "━━━━━━━━━━━━━━━━━━━━━━\n" "Admin yang handle, silahkan chat buyer nya untuk minta password sementara!\n" "━━━━━━━━━━━━━━━━━━━━━━")
            try:
                order_ch = guild.get_channel(ORDER_CHANNEL_ID)
                if order_ch:
                    notif = discord.Embed(title="🛒  ORDER BARU MASUK!  •  VILOG", description=f"**Buyer:** {interaction.user.mention}\n**Username:** {self.username.value}\n**Order:** {jum} Robux\n**Total:** **{format_rupiah(harga)}**\n**Ticket:** {ch.mention}", color=MERAH)
                    notif.set_footer(text="PG STORE • Project by Mipi Store • Minta password sementara via DM / chat ticket!")
                    await order_ch.send(embed=notif)
            except Exception as e: print(f"notif order error: {e}")
            await interaction.response.send_message(f"✅ Ticket VILOG dibuat: {ch.mention}\n**Total: {format_rupiah(harga)}**\n⚠️ Cek pesan password di dalam ticket ya!", ephemeral=True)
        except ValueError:
            try: await interaction.response.send_message("❌ Order harus angka! Contoh: 500", ephemeral=True)
            except: pass

class TicketVisendView(discord.ui.View):
    def __init__(self): super().__init__(timeout=None)
    @discord.ui.button(label="📦  BUAT TICKET VISEND", style=discord.ButtonStyle.danger, custom_id="ticket_pg_visend_only")
    async def ticket_visend(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.channel.id != TICKET_CHANNEL_ID:
            await interaction.response.send_message("❌ Order cuma di <#1576024560724217946> aja!", ephemeral=True); return
        try: await interaction.response.send_modal(OrderVisendModal())
        except Exception as e: print(f"visend error: {e}")

class TicketVilogView(discord.ui.View):
    def __init__(self): super().__init__(timeout=None)
    @discord.ui.button(label="📦  BUAT TICKET VILOG", style=discord.ButtonStyle.primary, custom_id="ticket_pg_vilog_only")
    async def ticket_vilog(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.channel.id != TICKET_CHANNEL_ID:
            await interaction.response.send_message("❌ Order cuma di <#1576024560724217946> aja!", ephemeral=True); return
        try: await interaction.response.send_modal(OrderVilogModal())
        except Exception as e: print(f"vilog error: {e}")

class TicketGabungView(discord.ui.View):
    def __init__(self): super().__init__(timeout=None)
    @discord.ui.button(label="🎫  ROBUX VISEND", style=discord.ButtonStyle.danger, custom_id="ticket_gabung_visend")
    async def gabung_visend(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.channel.id != TICKET_CHANNEL_ID:
            await interaction.response.send_message("❌ Order cuma di <#1576024560724217946> aja!", ephemeral=True); return
        try: await interaction.response.send_modal(OrderVisendModal())
        except Exception as e: print(f"visend error: {e}")
    @discord.ui.button(label="🎫  ROBUX VILOG", style=discord.ButtonStyle.primary, custom_id="ticket_gabung_vilog")
    async def gabung_vilog(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.channel.id != TICKET_CHANNEL_ID:
            await interaction.response.send_message("❌ Order cuma di <#1576024560724217946> aja!", ephemeral=True); return
        try: await interaction.response.send_modal(OrderVilogModal())
        except Exception as e: print(f"vilog error: {e}")

class KalkulatorModal(discord.ui.Modal, title="🧮 KALKULATOR ROBUX"):
    def __init__(self, jenis):
        super().__init__()
        self.jenis = jenis
    jumlah = discord.ui.TextInput(label="Mau berapa Robux?", placeholder="Contoh: 777", max_length=10)
    promo = discord.ui.TextInput(label="Kode Promo (opsional)", placeholder="MIPI10 / kosongin aja", required=False, max_length=20)
    async def on_submit(self, interaction: discord.Interaction):
        try:
            jum = int(self.jumlah.value.strip().replace(".", "").replace(",", ""))
            if jum <= 0:
                await interaction.response.send_message("❌ Jumlah harus lebih dari 0!", ephemeral=True); return
            if self.jenis == "vilog" and jum < 500:
                await interaction.response.send_message("❌ VILOG minimal 500 Robux!", ephemeral=True); return
            kode = self.promo.value.strip() if self.promo.value else None
            harga = hitung_harga(self.jenis, jum, kode)
            diskon = hitung_diskon(self.jenis, jum, kode)
            rates = load_harga()
            desc = ("━━━━━━━━━━━━━━━━━━━━━━\n" f"  **{self.jenis.upper()}  —  {jum} ROBUX**\n" "━━━━━━━━━━━━━━━━━━━━━━\n\n" f"**Rate**\n>  Rp {rates[self.jenis]} / Robux\n\n" f"**Jumlah**\n>  {jum} Robux\n\n")
            if diskon > 0: desc += f"**Diskon ({kode.upper()})**\n>  -{format_rupiah(diskon)}\n\n"
            desc += f"**Total Bayar**\n>  **{format_rupiah(harga)}**\n\n" "━━━━━━━━━━━━━━━━━━━━━━\n" "Mau order? Ke <#1576024560724217946> buat order!\n" "━━━━━━━━━━━━━━━━━━━━━━"
            embed = discord.Embed(title="🧮  HASIL HITUNG  •  PG STORE V2", description=desc, color=MERAH)
            embed.set_footer(text="PG STORE V2  •  Project by Mipi Store")
            await interaction.response.send_message(embed=embed, ephemeral=True)
        except ValueError:
            await interaction.response.send_message("❌ Harus angka! Contoh: 777", ephemeral=True)

class PricelistView(discord.ui.View):
    def __init__(self): super().__init__(timeout=None)
    @discord.ui.button(label="🧮  KALKULATOR VISEND", style=discord.ButtonStyle.danger, custom_id="calc_visend")
    async def calc_visend(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(KalkulatorModal("visend"))
    @discord.ui.button(label="🧮  KALKULATOR VILOG", style=discord.ButtonStyle.primary, custom_id="calc_vilog")
    async def calc_vilog(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(KalkulatorModal("vilog"))
    @discord.ui.button(label="📦  CEK STOCK", style=discord.ButtonStyle.secondary, custom_id="cek_stock_v2")
    async def cek_stock(self, interaction: discord.Interaction, button: discord.ui.Button):
        s = load_stock()
        await interaction.response.send_message(f"📦 **STOK SAAT INI:**\n> VISEND: **{s['visend']:,} Robux**\n> VILOG: **{s['vilog']:,} Robux**", ephemeral=True)
    @discord.ui.button(label="🏆  TOP BUYER", style=discord.ButtonStyle.success, custom_id="top_buyer_v2")
    async def top_buyer_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        leader = load_leader()
        if not leader:
            await interaction.response.send_message("🏆 Belum ada Top Buyer!", ephemeral=True); return
        teks = "🏆 **TOP 5 BUYER**\n\n"
        for i, (uid, total) in enumerate(sorted(leader.items(), key=lambda x: x[1], reverse=True)[:5], 1):
            teks += f"{i}. <@{uid}> — **{format_rupiah(total)}**\n"
        await interaction.response.send_message(teks, ephemeral=True)
    @discord.ui.button(label="🎫  ORDER DISINI", style=discord.ButtonStyle.success, custom_id="pricelist_order")
    async def order(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message("✅ Ke <#1576024560724217946> buat order! Klik tombol VISEND / VILOG disana!", ephemeral=True)

class UbahRateModal(discord.ui.Modal, title="✏️ UBAH RATE"):
    jenis = discord.ui.TextInput(label="Jenis (visend / vilog)", placeholder="visend", max_length=10)
    rate = discord.ui.TextInput(label="Rate baru (angka aja)", placeholder="145", max_length=10)
    async def on_submit(self, interaction: discord.Interaction):
        try:
            j = self.jenis.value.lower().strip(); r = int(self.rate.value.strip())
            data = load_harga(); data[j] = r; save_harga(data)
            await interaction.response.send_message(f"✅ RATE DIUBAH!\n**{j.upper()}** sekarang Rp {r} / Robux\nSemua jumlah otomatis ikut berubah!", ephemeral=True)
        except:
            try: await interaction.response.send_message("❌ Format salah!", ephemeral=True)
            except: pass

class AdminHargaView(discord.ui.View):
    def __init__(self): super().__init__(timeout=None)
    @discord.ui.button(label="✏️  UBAH RATE", style=discord.ButtonStyle.danger, custom_id="ubah_harga")
    async def ubah(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not interaction.user.guild_permissions.administrator:
            await interaction.response.send_message("❌ Cuma Admin!", ephemeral=True); return
        await interaction.response.send_modal(UbahRateModal())
    @discord.ui.button(label="👀  LIAT HARGA", style=discord.ButtonStyle.success, custom_id="liat_harga")
    async def liat(self, interaction: discord.Interaction, button: discord.ui.Button):
        try: await interaction.response.send_message(embed=buat_embed_pricelist(), ephemeral=True)
        except: pass

class UbahTeksPayModal(discord.ui.Modal, title="✏️ UBAH TEKS PAY"):
    teks = discord.ui.TextInput(label="Teks Pembayaran Baru", placeholder="Scan QRIS diatas, kirim bukti ke ticket!", style=discord.TextStyle.paragraph, max_length=1000)
    async def on_submit(self, interaction: discord.Interaction):
        try:
            data = load_pay(); data["teks"] = self.teks.value; save_pay(data)
            await interaction.response.send_message(f"✅ TEKS PAY DIUBAH!", ephemeral=True)
        except: pass

class UbahQrisModal(discord.ui.Modal, title="🖼️ UBAH LINK QRIS"):
    link = discord.ui.TextInput(label="Link Gambar QRIS", placeholder="https://i.imgur.com/qris-kamu.png", max_length=500)
    async def on_submit(self, interaction: discord.Interaction):
        try:
            data = load_pay(); data["qris"] = self.link.value.strip(); save_pay(data)
            await interaction.response.send_message(f"✅ QRIS DIUBAH!", ephemeral=True)
        except: pass

class AdminPayView(discord.ui.View):
    def __init__(self): super().__init__(timeout=None)
    @discord.ui.button(label="✏️  UBAH TEKS PAY", style=discord.ButtonStyle.danger, custom_id="ubah_teks_pay")
    async def ubah_teks(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not interaction.user.guild_permissions.administrator:
            await interaction.response.send_message("❌ Cuma Admin!", ephemeral=True); return
        await interaction.response.send_modal(UbahTeksPayModal())
    @discord.ui.button(label="🖼️  UBAH QRIS", style=discord.ButtonStyle.primary, custom_id="ubah_qris")
    async def ubah_qris(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not interaction.user.guild_permissions.administrator:
            await interaction.response.send_message("❌ Cuma Admin!", ephemeral=True); return
        await interaction.response.send_modal(UbahQrisModal())
    @discord.ui.button(label="👀  LIAT PAY", style=discord.ButtonStyle.success, custom_id="liat_pay")
    async def liat(self, interaction: discord.Interaction, button: discord.ui.Button):
        try: await interaction.response.send_message(embed=buat_embed_pay(), ephemeral=True)
        except: pass

class AdminModernView(discord.ui.View):
    def __init__(self): super().__init__(timeout=None)
    @discord.ui.button(label="📦 SET STOCK", style=discord.ButtonStyle.primary, custom_id="admin_set_stock")
    async def set_stock_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not interaction.user.guild_permissions.administrator:
            await interaction.response.send_message("❌ Cuma Admin!", ephemeral=True); return
        await interaction.response.send_message("Ketik `/set_stock visend 100000` untuk set stock!", ephemeral=True)
    @discord.ui.button(label="🎁 BUAT PROMO", style=discord.ButtonStyle.success, custom_id="admin_buat_promo")
    async def promo_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not interaction.user.guild_permissions.administrator:
            await interaction.response.send_message("❌ Cuma Admin!", ephemeral=True); return
        await interaction.response.send_message("Ketik `/add_promo MIPI50 50` untuk bikin promo 50%!", ephemeral=True)
    @discord.ui.button(label="📊 DASHBOARD", style=discord.ButtonStyle.secondary, custom_id="admin_dashboard")
    async def dash_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not interaction.user.guild_permissions.administrator:
            await interaction.response.send_message("❌ Cuma Admin!", ephemeral=True); return
        stock = load_stock(); leader = load_leader(); v = load_vouch()
        await interaction.response.send_message(f"📊 **DASHBOARD**\n> Omset: {format_rupiah(sum(leader.values()))}\n> Vouch: {v['count']}\n> Stock VISEND: {stock['visend']:,}\n> Stock VILOG: {stock['vilog']:,}", ephemeral=True)

@bot.tree.command(name="panel_admin_harga", description="Kirim Panel Ngatur Harga")
@app_commands.checks.has_permissions(administrator=True)
async def panel_admin_harga(interaction: discord.Interaction):
    try:
        await interaction.response.send_message("✅ Panel Admin Harga terkirim!", ephemeral=True)
        desc = "━━━━━━━━━━━━━━━━━━━━━━\n  **PANEL ADMIN — NGATUR RATE**\n━━━━━━━━━━━━━━━━━━━━━━\n\nKlik tombol dibawah buat ngatur rate!\nRate berubah = semua harga otomatis berubah!\n\n━━━━━━━━━━━━━━━━━━━━━━"
        embed = discord.Embed(title="⚙️  PANEL ADMIN  •  HARGA", description=desc, color=MERAH)
        embed.set_footer(text="PG STORE  •  Project by Mipi Store")
        await interaction.channel.send(embed=embed, view=AdminHargaView())
    except Exception as e: print(e)

@bot.tree.command(name="panel_admin_pay", description="Kirim Panel Ngatur Pay")
@app_commands.checks.has_permissions(administrator=True)
async def panel_admin_pay(interaction: discord.Interaction):
    try:
        await interaction.response.send_message("✅ Panel Admin Pay terkirim!", ephemeral=True)
        desc = "━━━━━━━━━━━━━━━━━━━━━━\n  **PANEL ADMIN — NGATUR PAY**\n━━━━━━━━━━━━━━━━━━━━━━\n\nAtur teks & QRIS pembayaran disini.\n**QRIS ONLY!**\n\n━━━━━━━━━━━━━━━━━━━━━━"
        embed = discord.Embed(title="⚙️  PANEL ADMIN  •  PAY", description=desc, color=MERAH)
        embed.set_footer(text="PG STORE  •  Project by Mipi Store")
        await interaction.channel.send(embed=embed, view=AdminPayView())
    except Exception as e: print(e)

@bot.tree.command(name="panel_admin_modern", description="Kirim Panel Admin Modern - Stock + Promo + Dashboard")
@app_commands.checks.has_permissions(administrator=True)
async def panel_admin_modern(interaction: discord.Interaction):
    try:
        await interaction.response.send_message("✅ Panel Admin Modern terkirim!", ephemeral=True)
        embed = discord.Embed(title="⚙️  PANEL ADMIN MODERN  •  PG STORE V2", description="Atur Stock, Promo & Liat Dashboard disini!\n\n`/set_stock` • `/add_promo` • `/dashboard`", color=BIRU)
        embed.set_footer(text="PG STORE V2 • Project by Mipi Store")
        await interaction.channel.send(embed=embed, view=AdminModernView())
    except Exception as e: print(e)

@bot.tree.command(name="panel_pricelist", description="Kirim Panel Pricelist + Kalkulator")
async def panel_pricelist(interaction: discord.Interaction):
    try:
        await interaction.response.send_message("✅ Panel Pricelist + Kalkulator terkirim!", ephemeral=True)
        await interaction.channel.send(embed=buat_embed_pricelist(), view=PricelistView())
    except Exception as e: print(e)

@bot.tree.command(name="panel_pay", description="Kirim Panel Pay - QRIS Only")
async def panel_pay(interaction: discord.Interaction):
    try:
        await interaction.response.send_message("✅ Panel Pay terkirim!", ephemeral=True)
        await interaction.channel.send(embed=buat_embed_pay())
    except Exception as e: print(e)

@bot.tree.command(name="panel_verifikasi", description="Kirim Panel Verifikasi")
async def panel_verifikasi(interaction: discord.Interaction):
    try:
        await interaction.response.send_message("✅ Panel Verifikasi terkirim!", ephemeral=True)
        desc = ("━━━━━━━━━━━━━━━━━━━━━━\n" "  **SELAMAT DATANG DI PG STORE**\n" "━━━━━━━━━━━━━━━━━━━━━━\n\n" "Halo, selamat datang! 👋\n\n" "Silahkan verifikasi dulu\n" "untuk membuka semua channel toko.\n\n" "━━━━━━━━━━━━━━━━━━━━━━\n" "Klik tombol di bawah ini ⬇️\n" "━━━━━━━━━━━━━━━━━━━━━━")
        embed = discord.Embed(title="✅  VERIFIKASI  •  PG STORE", description=desc, color=MERAH)
        embed.set_image(url=BANNER_URL)
        embed.set_footer(text="PG STORE  •  Project by Mipi Store")
        await interaction.channel.send(embed=embed, view=VerifyView())
    except Exception as e: print(e)

@bot.tree.command(name="panel_ticket", description="Kirim Panel Ticket Ala BuxBee - 1 Panel 2 Tombol")
async def panel_ticket(interaction: discord.Interaction):
    if interaction.channel.id != TICKET_CHANNEL_ID:
        await interaction.response.send_message("❌ Panel ticket khusus di <#1576024560724217946> aja lek!", ephemeral=True); return
    try:
        await interaction.response.send_message("✅ Panel Ticket PG STORE terkirim!", ephemeral=True)
        desc = ("**Order Here!**\n\n" "Selamat datang di layanan pemesanan\n" "PG STORE 🎉! Gunakan fitur ini untuk\n" "melakukan pemesanan atau bertanya seputar\n" "produk kami.\n\n" "📋 **CARA MEMBUKA TICKET**\n" "1. Klik tombol di bawah ini.\n" "2. Isi form Pesanan Robux.\n" "3. Channel privat baru akan muncul untuk\n" "kamu.")
        embed = discord.Embed(title="🎫 PG STORE Ticket", description=desc, color=MERAH)
        embed.set_image(url=BANNER_URL)
        embed.set_footer(text="Project by Mipi Store")
        await interaction.channel.send(embed=embed, view=TicketGabungView())
    except Exception as e: print(e)

@bot.tree.command(name="panel_ticket_visend", description="Kirim Panel Ticket VISEND aja - Khusus #open • ticket")
async def panel_ticket_visend(interaction: discord.Interaction):
    if interaction.channel.id != TICKET_CHANNEL_ID:
        await interaction.response.send_message("❌ Ticket khusus di <#1576024560724217946> aja lek!", ephemeral=True); return
    try:
        await interaction.response.send_message("✅ Panel Ticket VISEND terkirim!", ephemeral=True)
        desc = ("━━━━━━━━━━━━━━━━━━━━━━\n" "  **MAU ORDER VISEND?**\n" "━━━━━━━━━━━━━━━━━━━━━━\n\n" "📦  **VISEND**\n" ">  Rate Murah • Proses Cepat\n" ">  Mau berapa pun bisa\n" ">  Tanpa minimal order\n\n" "━━━━━━━━━━━━━━━━━━━━━━\n" "Klik tombol di bawah buat buat ticket ⬇️\n" "━━━━━━━━━━━━━━━━━━━━━━")
        embed = discord.Embed(title="🎫  TICKET VISEND  •  PG STORE", description=desc, color=MERAH)
        embed.set_image(url=BANNER_URL)
        embed.set_footer(text="PG STORE  •  Project by Mipi Store")
        await interaction.channel.send(embed=embed, view=TicketVisendView())
    except Exception as e: print(e)

@bot.tree.command(name="panel_ticket_vilog", description="Kirim Panel Ticket VILOG aja - Khusus #open • ticket")
async def panel_ticket_vilog(interaction: discord.Interaction):
    if interaction.channel.id != TICKET_CHANNEL_ID:
        await interaction.response.send_message("❌ Ticket khusus di <#1576024560724217946> aja lek!", ephemeral=True); return
    try:
        await interaction.response.send_message("✅ Panel Ticket VILOG terkirim!", ephemeral=True)
        desc = ("━━━━━━━━━━━━━━━━━━━━━━\n" "  **MAU ORDER VILOG?**\n" "━━━━━━━━━━━━━━━━━━━━━━\n\n" "📦  **VILOG**\n" ">  Via Login • Aman\n" ">  Minimal 500 Robux\n" ">  Proses Cepat\n\n" "━━━━━━━━━━━━━━━━━━━━━━\n" "Klik tombol di bawah buat buat ticket ⬇️\n" "━━━━━━━━━━━━━━━━━━━━━━")
        embed = discord.Embed(title="🎫  TICKET VILOG  •  PG STORE", description=desc, color=MERAH)
        embed.set_image(url=BANNER_URL)
        embed.set_footer(text="PG STORE  •  Project by Mipi Store")
        await interaction.channel.send(embed=embed, view=TicketVilogView())
    except Exception as e: print(e)

@bot.tree.command(name="panel_log", description="Kirim Panel Log Order")
async def panel_log(interaction: discord.Interaction):
    try:
        await interaction.response.send_message("✅ Panel Log terkirim!", ephemeral=True)
        desc = ("━━━━━━━━━━━━━━━━━━━━━━\n" "  **LOG ORDER — PG STORE**\n" "━━━━━━━━━━━━━━━━━━━━━━\n\n" "Semua order yang berhasil\n" "akan dicatat disini secara otomatis.\n\n" "📦  Visend  •  Vilog\n" "✅  Terbukti Aman & Terpercaya\n\n" "━━━━━━━━━━━━━━━━━━━━━━\n" "Terima kasih sudah order di PG STORE!\n" "━━━━━━━━━━━━━━━━━━━━━━")
        embed = discord.Embed(title="📝  LOG ORDER  •  PG STORE", description=desc, color=MERAH)
        embed.set_image(url=BANNER_URL)
        embed.set_footer(text="PG STORE  •  Project by Mipi Store")
        await interaction.channel.send(embed=embed)
    except Exception as e: print(e)

bot.run(TOKEN)
