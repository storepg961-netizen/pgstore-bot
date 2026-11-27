import discord
import os
import json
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

# ============ DATA HARGA & PAY ============
HARGA_FILE = "harga.json"
PAY_FILE = "pay.json"

def load_harga():
    if os.path.exists(HARGA_FILE):
        with open(HARGA_FILE, "r") as f: return json.load(f)
    return {"visend": {"100": 15000, "500": 70000, "1000": 135000}, "vilog": {"100": 13000, "500": 60000, "1000": 120000}}

def save_harga(data):
    with open(HARGA_FILE, "w") as f: json.dump(data, f, indent=2)

def load_pay():
    if os.path.exists(PAY_FILE):
        with open(PAY_FILE, "r") as f: return json.load(f)
    return {"teks": "Scan QRIS diatas, lalu kirim bukti pembayaran ke ticket!\n\n⚠️ Pastikan nominal sesuai!\n⚠️ Jangan lupa kirim bukti!", "qris": "https://raw.githubusercontent.com/storepg961-netizen/pgstore-bot/main/IMG_7315.png"}

def save_pay(data):
    with open(PAY_FILE, "w") as f: json.dump(data, f, indent=2)

def format_rupiah(n): return f"Rp. {n:,}".replace(",", ".")

def buat_embed_pricelist():
    data = load_harga()
    desc = "**🔴 HARGA ROBUX - PG STORE**\n\n"
    for jenis in ["visend", "vilog"]:
        desc += f"**📦 {jenis.upper()}**\n"
        for jumlah in sorted(data[jenis], key=lambda x: int(x)):
            desc += f"> {jumlah} Robux = {format_rupiah(data[jenis][jumlah])}\n"
        desc += "\n"
    desc += "**PG STORE - FULL MERAH**"
    return discord.Embed(title="📋 PRICELIST PG STORE", description=desc, color=MERAH)

def buat_embed_pay():
    data = load_pay()
    embed = discord.Embed(title="💳 PEMBAYARAN PG STORE", description=f"**HANYA QRIS!**\n\n{data['teks']}", color=MERAH)
    if data['qris'] and data['qris'].startswith("http"):
        embed.set_image(url=data['qris'])
    embed.set_footer(text="PG STORE • QRIS ONLY")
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
    # Biar tombol gak mati pas restart
    bot.add_view(VerifyView())
    bot.add_view(TicketView())
    bot.add_view(AdminHargaView())
    bot.add_view(AdminPayView())
    bot.add_view(CloseTicketView())
    await bot.tree.sync()
    print(f"LOGIN {bot.user} - PG STORE AKTIF!")

@bot.tree.command(name="setup", description="Setup Full PG STORE")
@app_commands.checks.has_permissions(administrator=True)
async def setup(interaction: discord.Interaction):
    await interaction.response.send_message("⏳ Lagi setup...", ephemeral=True)
    guild = interaction.guild
    created = {}
    for name, color, perm in ROLES:
        role = discord.utils.get(guild.roles, name=name)
        if not role:
            role = await guild.create_role(name=name, colour=discord.Colour(color), permissions=perm, hoist=True)
        created[name] = role
    member_role = created["🤍 MEMBER | PG STORE"]
    admin_role = created["💎 ADMIN | PG STORE"]

    # Cek kategori biar gak duplikat
    cat = discord.utils.get(guild.categories, name="🔴 PG STORE")
    if not cat:
        cat = await guild.create_category("🔴 PG STORE")

    async def get_or_create(name, overwrites):
        ch = discord.utils.get(guild.text_channels, name=name)
        if not ch:
            ch = await guild.create_text_channel(name, category=cat, overwrites=overwrites)
        return ch

    verify_overwrites = {guild.default_role: discord.PermissionOverwrite(read_messages=True, send_messages=False), member_role: discord.PermissionOverwrite(read_messages=False)}
    await get_or_create("✅┃verifikasi", verify_overwrites)
    member_only = {guild.default_role: discord.PermissionOverwrite(read_messages=False), member_role: discord.PermissionOverwrite(read_messages=True, send_messages=True)}
    await get_or_create("🎫┃beli-disini", member_only)
    await get_or_create("📋┃list-harga", member_only)
    await get_or_create("💳┃pembayaran-pay", member_only)
    await get_or_create("📝┃log-order", member_only)
    admin_only = {guild.default_role: discord.PermissionOverwrite(read_messages=False), admin_role: discord.PermissionOverwrite(read_messages=True, send_messages=True)}
    await get_or_create("⚙️┃admin-harga", admin_only)
    await get_or_create("⚙️┃admin-pay", admin_only)
    await interaction.followup.send("✅ SETUP BERHASIL!", ephemeral=True)

class VerifyView(discord.ui.View):
    def __init__(self): super().__init__(timeout=None)
    @discord.ui.button(label="✅ VERIFIKASI", style=discord.ButtonStyle.danger, custom_id="verify_pg")
    async def verify(self, interaction: discord.Interaction, button: discord.ui.Button):
        role = discord.utils.get(interaction.guild.roles, name="🤍 MEMBER | PG STORE")
        if role in interaction.user.roles:
            await interaction.response.send_message("❌ Kamu udah verifikasi!", ephemeral=True); return
        await interaction.user.add_roles(role)
        await interaction.response.send_message("✅ VERIFIKASI BERHASIL!", ephemeral=True)

class CloseTicketView(discord.ui.View):
    def __init__(self): super().__init__(timeout=None)
    @discord.ui.button(label="🔒 CLOSE TICKET", style=discord.ButtonStyle.secondary, custom_id="close_ticket_pg")
    async def close(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message("🔒 Ticket ditutup dalam 3 detik...", ephemeral=True)
        import asyncio
        await asyncio.sleep(3)
        await interaction.channel.delete()

class TicketView(discord.ui.View):
    def __init__(self): super().__init__(timeout=None)
    @discord.ui.button(label="🎫 BUAT TICKET", style=discord.ButtonStyle.danger, custom_id="ticket_pg")
    async def ticket(self, interaction: discord.Interaction, button: discord.ui.Button):
        guild = interaction.guild
        overwrites = {guild.default_role: discord.PermissionOverwrite(read_messages=False), interaction.user: discord.PermissionOverwrite(read_messages=True, send_messages=True)}
        ch = await guild.create_text_channel(f"🎫┃ticket-{interaction.user.name}", overwrites=overwrites)
        embed = discord.Embed(title="🎫 TICKET PG STORE", description=f"Halo {interaction.user.mention}\n\n**Isi Format:**\nNama Roblox:\nJumlah Robux:\nMetode Bayar:", color=MERAH)
        await ch.send(embed=embed, view=CloseTicketView())
        await interaction.response.send_message(f"✅ Ticket: {ch.mention}", ephemeral=True)

# ============ MODAL HARGA ============
class UbahHargaModal(discord.ui.Modal, title="✏️ UBAH HARGA"):
    jenis = discord.ui.TextInput(label="Jenis (visend / vilog)", placeholder="visend", max_length=10)
    jumlah = discord.ui.TextInput(label="Jumlah Robux", placeholder="100", max_length=10)
    harga = discord.ui.TextInput(label="Harga Rupiah (angka aja)", placeholder="15000", max_length=10)
    async def on_submit(self, interaction: discord.Interaction):
        try:
            j = self.jenis.value.lower().strip(); jum = int(self.jumlah.value.strip()); har = int(self.harga.value.strip())
            data = load_harga(); data[j][str(jum)] = har; save_harga(data)
            await interaction.response.send_message(f"✅ BERHASIL!\n**{j.upper()}** - {jum} Robux = {format_rupiah(har)}", ephemeral=True)
        except: await interaction.response.send_message("❌ Format salah!", ephemeral=True)

class HapusHargaModal(discord.ui.Modal, title="🗑️ HAPUS HARGA"):
    jenis = discord.ui.TextInput(label="Jenis (visend / vilog)", placeholder="visend", max_length=10)
    jumlah = discord.ui.TextInput(label="Jumlah Robux yang dihapus", placeholder="100", max_length=10)
    async def on_submit(self, interaction: discord.Interaction):
        j = self.jenis.value.lower().strip(); jum = self.jumlah.value.strip()
        data = load_harga()
        if jum in data.get(j, {}):
            del data[j][jum]; save_harga(data)
            await interaction.response.send_message(f"✅ {j.upper()} {jum} Robux dihapus!", ephemeral=True)
        else: await interaction.response.send_message("❌ Harga itu ga ada!", ephemeral=True)

class AdminHargaView(discord.ui.View):
    def __init__(self): super().__init__(timeout=None)
    @discord.ui.button(label="✏️ UBAH / TAMBAH HARGA", style=discord.ButtonStyle.danger, custom_id="ubah_harga")
    async def ubah(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not interaction.user.guild_permissions.administrator:
            await interaction.response.send_message("❌ Cuma Admin!", ephemeral=True); return
        await interaction.response.send_modal(UbahHargaModal())
    @discord.ui.button(label="🗑️ HAPUS HARGA", style=discord.ButtonStyle.secondary, custom_id="hapus_harga_btn")
    async def hapus(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not interaction.user.guild_permissions.administrator:
            await interaction.response.send_message("❌ Cuma Admin!", ephemeral=True); return
        await interaction.response.send_modal(HapusHargaModal())
    @discord.ui.button(label="👀 LIAT HARGA", style=discord.ButtonStyle.success, custom_id="liat_harga")
    async def liat(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message(embed=buat_embed_pricelist(), ephemeral=True)

# ============ MODAL PAY - QRIS ONLY + TEKS ============
class UbahTeksPayModal(discord.ui.Modal, title="✏️ UBAH TEKS PAY"):
    teks = discord.ui.TextInput(label="Teks Pembayaran Baru", placeholder="Scan QRIS diatas, kirim bukti ke ticket!", style=discord.TextStyle.paragraph, max_length=1000)
    async def on_submit(self, interaction: discord.Interaction):
        data = load_pay(); data["teks"] = self.teks.value; save_pay(data)
        await interaction.response.send_message(f"✅ TEKS PAY DIUBAH!\n\n{self.teks.value}\n\nKetik `/panel_pay` lagi di #pembayaran-pay buat update!", ephemeral=True)

class UbahQrisModal(discord.ui.Modal, title="🖼️ UBAH LINK QRIS"):
    link = discord.ui.TextInput(label="Link Gambar QRIS", placeholder="https://i.imgur.com/qris-kamu.png", max_length=500)
    async def on_submit(self, interaction: discord.Interaction):
        data = load_pay(); data["qris"] = self.link.value.strip(); save_pay(data)
        await interaction.response.send_message(f"✅ QRIS DIUBAH!\n\n{self.link.value}", ephemeral=True)

class AdminPayView(discord.ui.View):
    def __init__(self): super().__init__(timeout=None)
    @discord.ui.button(label="✏️ UBAH TEKS PAY", style=discord.ButtonStyle.danger, custom_id="ubah_teks_pay")
    async def ubah_teks(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not interaction.user.guild_permissions.administrator:
            await interaction.response.send_message("❌ Cuma Admin!", ephemeral=True); return
        await interaction.response.send_modal(UbahTeksPayModal())
    @discord.ui.button(label="🖼️ UBAH QRIS", style=discord.ButtonStyle.primary, custom_id="ubah_qris")
    async def ubah_qris(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not interaction.user.guild_permissions.administrator:
            await interaction.response.send_message("❌ Cuma Admin!", ephemeral=True); return
        await interaction.response.send_modal(UbahQrisModal())
    @discord.ui.button(label="👀 LIAT PAY", style=discord.ButtonStyle.success, custom_id="liat_pay")
    async def liat(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message(embed=buat_embed_pay(), ephemeral=True)

@bot.tree.command(name="panel_admin_harga", description="Kirim Panel Ngatur Harga")
@app_commands.checks.has_permissions(administrator=True)
async def panel_admin_harga(interaction: discord.Interaction):
    await interaction.response.send_message("✅ Panel Admin Harga terkirim!", ephemeral=True)
    embed = discord.Embed(title="⚙️ PANEL ADMIN - NGATUR HARGA", description="Klik tombol dibawah buat ngatur harga!", color=MERAH)
    await interaction.channel.send(embed=embed, view=AdminHargaView())

@bot.tree.command(name="panel_admin_pay", description="Kirim Panel Ngatur Pay - QRIS Only")
@app_commands.checks.has_permissions(administrator=True)
async def panel_admin_pay(interaction: discord.Interaction):
    await interaction.response.send_message("✅ Panel Admin Pay terkirim!", ephemeral=True)
    embed = discord.Embed(title="⚙️ PANEL ADMIN - NGATUR PAY", description="**QRIS ONLY + TEKS!**\n\nKlik tombol dibawah buat ngatur:\n**✏️ UBAH TEKS** = Ganti teks pembayaran\n**🖼️ UBAH QRIS** = Ganti foto QRIS\n**👀 LIAT** = Liat hasil nya", color=MERAH)
    await interaction.channel.send(embed=embed, view=AdminPayView())

@bot.tree.command(name="panel_pricelist", description="Kirim Panel Pricelist")
async def panel_pricelist(interaction: discord.Interaction):
    await interaction.response.send_message("✅ Panel Pricelist terkirim!", ephemeral=True)
    await interaction.channel.send(embed=buat_embed_pricelist())

@bot.tree.command(name="panel_pay", description="Kirim Panel Pay - QRIS Only")
async def panel_pay(interaction: discord.Interaction):
    await interaction.response.send_message("✅ Panel Pay terkirim!", ephemeral=True)
    await interaction.channel.send(embed=buat_embed_pay())

@bot.tree.command(name="panel_verifikasi", description="Kirim Panel Verifikasi")
async def panel_verifikasi(interaction: discord.Interaction):
    await interaction.response.send_message("✅ Panel Verifikasi terkirim!", ephemeral=True)
    embed = discord.Embed(title="✅ VERIFIKASI - PG STORE", description="**SELAMAT DATANG DI PG STORE**\n\nKlik tombol dibawah untuk verifikasi!", color=MERAH)
    await interaction.channel.send(embed=embed, view=VerifyView())

@bot.tree.command(name="panel_ticket", description="Kirim Panel Ticket")
async def panel_ticket(interaction: discord.Interaction):
    await interaction.response.send_message("✅ Panel Ticket terkirim!", ephemeral=True)
    embed = discord.Embed(title="🎫 PG STORE - BELI DISINI", description="**SELAMAT DATANG DI PG STORE**\n\nKlik tombol dibawah untuk order!", color=MERAH)
    await interaction.channel.send(embed=embed, view=TicketView())

@bot.tree.command(name="panel_log", description="Kirim Panel Log Order")
async def panel_log(interaction: discord.Interaction):
    await interaction.response.send_message("✅ Panel Log terkirim!", ephemeral=True)
    embed = discord.Embed(title="📝 LOG ORDER PG STORE", description="Semua order berhasil akan dicatat disini!", color=MERAH)
    await interaction.channel.send(embed=embed)

bot.run(TOKEN)
