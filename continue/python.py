import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.widgets import Slider, TextBox

# =========================================================
# 1️⃣ SİSTEM PARAMETRELERİ (FİZİKSEL KARŞILIKLAR)
# =========================================================
fc = 1.0                 # Taşıyıcı frekans (normalize – ultrasonik gibi düşün)
samples_per_bit = 200    # 1 bit kaç örnekten oluşuyor
threshold = 0.4          # Bit karar eşiği (okuma kriteri)

# =========================================================
# 2️⃣ BAŞLANGIÇ BYTE (KULLANICI DEĞİŞTİREBİLİR)
# =========================================================
byte_string = "10110011"

# =========================================================
# 3️⃣ SİNYAL ÜRETİMİ (SES DALGASI + GÜRÜLTÜ)
# =========================================================
def generate_signal(bits, noise_amp):
    total_bits = len(bits)
    total_samples = total_bits * samples_per_bit
    t = np.linspace(0, total_bits, total_samples)

    signal = np.zeros(total_samples)

    for i, bit in enumerate(bits):
        start = i * samples_per_bit
        end = start + samples_per_bit

        # ASK: Bit = 1 → ses var, Bit = 0 → ses yok
        signal[start:end] = bit * np.cos(2 * np.pi * fc * t[start:end])

    # Ortam gürültüsü
    noise = noise_amp * np.random.randn(total_samples)
    return signal + noise

# =========================================================
# 4️⃣ GLOBAL DURUM DEĞİŞKENLERİ
# =========================================================
bits_tx = [int(b) for b in byte_string]
signal = generate_signal(bits_tx, 0.1)

decoded_bits = []
bit_errors = 0
bit_box = None

# =========================================================
# 5️⃣ FIGURE VE EKSENLER
# =========================================================
fig = plt.figure(figsize=(11, 5))
gs = fig.add_gridspec(1, 2, width_ratios=[3, 1])

ax = fig.add_subplot(gs[0])
info_ax = fig.add_subplot(gs[1])
info_ax.axis("off")

ax.set_ylim(-1.5, 1.5)
ax.set_xlim(0, samples_per_bit)
ax.set_xlabel("Zaman Örnekleri")
ax.set_ylabel("Genlik (Titreşim)")

line, = ax.plot([], [], lw=2)

# =========================================================
# 6️⃣ GÜRÜLTÜ SLIDER
# =========================================================
ax_noise = plt.axes([0.15, 0.03, 0.6, 0.03])
noise_slider = Slider(ax_noise, "Gürültü", 0.0, 1.0, valinit=0.1)

# =========================================================
# 7️⃣ BYTE GİRİŞ TEXTBOX
# =========================================================
ax_box = plt.axes([0.15, 0.92, 0.25, 0.05])
text_box = TextBox(ax_box, "Gönderilen Byte", initial=byte_string)

# =========================================================
# 8️⃣ CALLBACK FONKSİYONLARI
# =========================================================
def update_noise(val):
    global signal, decoded_bits, bit_errors
    decoded_bits = []
    bit_errors = 0
    signal = generate_signal(bits_tx, val)

noise_slider.on_changed(update_noise)

def submit_byte(text):
    global bits_tx, signal, decoded_bits, bit_errors
    if not all(c in "01" for c in text):
        return

    bits_tx = [int(b) for b in text]
    decoded_bits = []
    bit_errors = 0
    signal = generate_signal(bits_tx, noise_slider.val)

text_box.on_submit(submit_byte)

# =========================================================
# 9️⃣ ANİMASYON GÜNCELLEME FONKSİYONU
# =========================================================
def update(frame):
    global decoded_bits, bit_errors, bit_box

    total_bits = len(bits_tx)
    total_samples = total_bits * samples_per_bit

    if frame >= total_samples:
        return line,

    bit_index = frame // samples_per_bit
    start = bit_index * samples_per_bit
    end = start + samples_per_bit

    x = np.arange(samples_per_bit)
    y = signal[start:end]

    line.set_data(x, y)

    # Bit penceresi (okuma aralığı)
    if bit_box:
        bit_box.remove()

    bit_box = ax.axvspan(0, samples_per_bit, color="lightblue", alpha=0.3)

    # -----------------------------------------------------
    # 🔑 BIT OKUMA MANTIĞI (ORTALAMA GENLİK)
    # -----------------------------------------------------
    if frame % samples_per_bit == samples_per_bit - 1:
        avg_amplitude = np.mean(np.abs(y))
        bit_rx = int(avg_amplitude > threshold)
        decoded_bits.append(bit_rx)

        if bit_rx != bits_tx[bit_index]:
            bit_errors += 1

    # -----------------------------------------------------
    # BİLGİ PANELİ
    # -----------------------------------------------------
    info_ax.clear()
    info_ax.axis("off")

    tx = "".join(map(str, bits_tx))
    rx = "".join(map(str, decoded_bits)).ljust(len(bits_tx), "_")

    info_ax.text(0.05, 0.75, f"Gönderilen Byte:\n{tx}", fontsize=12)
    info_ax.text(0.05, 0.45, f"Okunan Byte:\n{rx}", fontsize=12)
    info_ax.text(0.05, 0.15, f"Bit Hata Sayısı:\n{bit_errors}", fontsize=12)

    ax.set_title(f"Aktif Bit: {bits_tx[bit_index]}")

    return line,

# =========================================================
# 🔁 ANİMASYONU BAŞLAT
# =========================================================
ani = FuncAnimation(
    fig,
    update,
    frames=100000,
    interval=20,
    blit=False
)

plt.show()
