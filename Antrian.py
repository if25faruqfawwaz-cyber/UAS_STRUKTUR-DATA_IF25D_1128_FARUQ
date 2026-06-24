"""
=====================================================
  SISTEM ANTRIAN RUMAH SAKIT - RS KASIH MUTIARA
  Aplikasi Manajemen Data dengan Flat File (CSV)
  Struktur Data: Queue + Linked List
  Operasi: CRUD, Sorting, Searching
=====================================================
"""

import csv
import os
import datetime

# ─────────────────────────────────────────────
#  STRUKTUR DATA 1: NODE & LINKED LIST
#  Digunakan untuk menyimpan riwayat kunjungan
# ─────────────────────────────────────────────

class Node:
    def __init__(self, data):
        self.data = data
        self.next = None

class LinkedList:
    def __init__(self):
        self.head = None

    def append(self, data):
        new_node = Node(data)
        if not self.head:
            self.head = new_node
            return
        current = self.head
        while current.next:
            current = current.next
        current.next = new_node

    def to_list(self):
        result = []
        current = self.head
        while current:
            result.append(current.data)
            current = current.next
        return result

    def search_by_name(self, keyword):
        results = []
        current = self.head
        while current:
            if keyword.lower() in current.data["nama"].lower():
                results.append(current.data)
            current = current.next
        return results


# ─────────────────────────────────────────────
#  STRUKTUR DATA 2: QUEUE (ANTRIAN PASIEN)
#  FIFO - First In First Out
# ─────────────────────────────────────────────

class Queue:
    def __init__(self):
        self._items = []

    def enqueue(self, item):
        self._items.append(item)

    def dequeue(self):
        if self.is_empty():
            return None
        return self._items.pop(0)

    def peek(self):
        if self.is_empty():
            return None
        return self._items[0]

    def is_empty(self):
        return len(self._items) == 0

    def size(self):
        return len(self._items)

    def to_list(self):
        return list(self._items)


# ─────────────────────────────────────────────
#  SORTING - Bubble Sort berdasarkan no_antrian
# ─────────────────────────────────────────────

def bubble_sort(data, key="no_antrian"):
    arr = list(data)
    n = len(arr)
    for i in range(n):
        for j in range(0, n - i - 1):
            if int(arr[j][key]) > int(arr[j + 1][key]):
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
    return arr


# ─────────────────────────────────────────────
#  SEARCHING - Linear Search berdasarkan ID
# ─────────────────────────────────────────────

def linear_search(data, id_pasien):
    for row in data:
        if row["id_pasien"] == id_pasien:
            return row
    return None


# ─────────────────────────────────────────────
#  MANAJEMEN FILE CSV
# ─────────────────────────────────────────────

FILE_ANTRIAN  = "antrian.csv"
FILE_RIWAYAT  = "riwayat.csv"

HEADER_ANTRIAN = ["no_antrian", "id_pasien", "nama", "poli", "keluhan", "waktu_daftar", "status"]
HEADER_RIWAYAT = ["id_pasien", "nama", "poli", "keluhan", "waktu_daftar", "waktu_selesai", "dokter"]

def init_csv():
    if not os.path.exists(FILE_ANTRIAN):
        with open(FILE_ANTRIAN, "w", newline="") as f:
            csv.DictWriter(f, fieldnames=HEADER_ANTRIAN).writeheader()
    if not os.path.exists(FILE_RIWAYAT):
        with open(FILE_RIWAYAT, "w", newline="") as f:
            csv.DictWriter(f, fieldnames=HEADER_RIWAYAT).writeheader()

def baca_csv(nama_file, header):
    rows = []
    if not os.path.exists(nama_file):
        return rows
    with open(nama_file, "r", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(dict(row))
    return rows

def tulis_csv(nama_file, header, data):
    with open(nama_file, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=header)
        writer.writeheader()
        writer.writerows(data)

def generate_id(data):
    if not data:
        return "P001"
    ids = [int(d["id_pasien"][1:]) for d in data if d.get("id_pasien", "").startswith("P")]
    return f"P{max(ids) + 1:03d}" if ids else "P001"

def generate_no_antrian(data):
    if not data:
        return 1
    nos = [int(d["no_antrian"]) for d in data]
    return max(nos) + 1


# ─────────────────────────────────────────────
#  OPERASI CRUD
# ─────────────────────────────────────────────

def tambah_pasien(antrian_queue):
    print("\n" + "═"*45)
    print("  DAFTARKAN PASIEN BARU")
    print("═"*45)
    nama    = input("  Nama Pasien    : ").strip()
    if not nama:
        print("  [!] Nama tidak boleh kosong.")
        return
    poli    = pilih_poli()
    keluhan = input("  Keluhan        : ").strip()

    data_antrian = baca_csv(FILE_ANTRIAN, HEADER_ANTRIAN)
    id_pasien    = generate_id(data_antrian)
    no_antrian   = generate_no_antrian(data_antrian)
    waktu        = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")

    pasien = {
        "no_antrian"   : no_antrian,
        "id_pasien"    : id_pasien,
        "nama"         : nama,
        "poli"         : poli,
        "keluhan"      : keluhan,
        "waktu_daftar" : waktu,
        "status"       : "Menunggu"
    }

    data_antrian.append(pasien)
    tulis_csv(FILE_ANTRIAN, HEADER_ANTRIAN, data_antrian)
    antrian_queue.enqueue(pasien)

    print(f"\n  ✓ Pasien berhasil didaftarkan!")
    print(f"  ID Pasien   : {id_pasien}")
    print(f"  No. Antrian : {no_antrian}")
    print(f"  Poli        : {poli}")
    print(f"  Estimasi    : Pasien ke-{antrian_queue.size()} dalam antrian")

def lihat_antrian(antrian_queue):
    print("\n" + "═"*65)
    print("  DAFTAR ANTRIAN AKTIF")
    print("═"*65)
    data = baca_csv(FILE_ANTRIAN, HEADER_ANTRIAN)
    aktif = [d for d in data if d["status"] == "Menunggu"]
    if not aktif:
        print("  Tidak ada pasien dalam antrian saat ini.")
        return
    sorted_data = bubble_sort(aktif, "no_antrian")
    print(f"  {'No':<5} {'ID':<6} {'Nama':<20} {'Poli':<15} {'Waktu Daftar'}")
    print("  " + "-"*60)
    for d in sorted_data:
        print(f"  {d['no_antrian']:<5} {d['id_pasien']:<6} {d['nama']:<20} {d['poli']:<15} {d['waktu_daftar']}")
    print(f"\n  Total antrian: {len(aktif)} pasien")

def panggil_pasien(antrian_queue):
    print("\n" + "═"*45)
    print("  PANGGIL PASIEN BERIKUTNYA")
    print("═"*45)

    data = baca_csv(FILE_ANTRIAN, HEADER_ANTRIAN)
    aktif = [d for d in data if d["status"] == "Menunggu"]
    if not aktif:
        print("  Tidak ada pasien dalam antrian.")
        return

    sorted_aktif = bubble_sort(aktif, "no_antrian")
    pasien = sorted_aktif[0]

    print(f"\n  Memanggil Pasien:")
    print(f"  No. Antrian : {pasien['no_antrian']}")
    print(f"  Nama        : {pasien['nama']}")
    print(f"  Poli        : {pasien['poli']}")
    print(f"  Keluhan     : {pasien['keluhan']}")

    dokter = input("\n  Nama Dokter  : ").strip() or "dr. Umum"
    waktu_selesai = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")

    # Update status di antrian
    for d in data:
        if d["id_pasien"] == pasien["id_pasien"] and d["status"] == "Menunggu":
            d["status"] = "Selesai"
            break
    tulis_csv(FILE_ANTRIAN, HEADER_ANTRIAN, data)

    # Simpan ke riwayat
    riwayat_data = baca_csv(FILE_RIWAYAT, HEADER_RIWAYAT)
    riwayat_data.append({
        "id_pasien"     : pasien["id_pasien"],
        "nama"          : pasien["nama"],
        "poli"          : pasien["poli"],
        "keluhan"       : pasien["keluhan"],
        "waktu_daftar"  : pasien["waktu_daftar"],
        "waktu_selesai" : waktu_selesai,
        "dokter"        : dokter
    })
    tulis_csv(FILE_RIWAYAT, HEADER_RIWAYAT, riwayat_data)

    # Dequeue dari queue
    antrian_queue.dequeue()
    print(f"\n  ✓ Pasien {pasien['nama']} telah ditangani oleh {dokter}.")

def cari_pasien():
    print("\n" + "═"*45)
    print("  CARI PASIEN")
    print("═"*45)
    print("  1. Cari di Antrian (by ID Pasien)")
    print("  2. Cari di Riwayat (by Nama)")
    pilihan = input("  Pilih [1/2]: ").strip()

    if pilihan == "1":
        id_cari = input("  Masukkan ID Pasien (contoh: P001): ").strip()
        data = baca_csv(FILE_ANTRIAN, HEADER_ANTRIAN)
        hasil = linear_search(data, id_cari)
        if hasil:
            print(f"\n  ✓ Pasien ditemukan:")
            for k, v in hasil.items():
                print(f"    {k:<20}: {v}")
        else:
            print(f"\n  [!] Pasien dengan ID '{id_cari}' tidak ditemukan.")

    elif pilihan == "2":
        keyword = input("  Masukkan nama (atau sebagian nama): ").strip()
        riwayat_list = LinkedList()
        for row in baca_csv(FILE_RIWAYAT, HEADER_RIWAYAT):
            riwayat_list.append(row)
        hasil = riwayat_list.search_by_name(keyword)
        if hasil:
            print(f"\n  ✓ Ditemukan {len(hasil)} riwayat:")
            print(f"  {'ID':<6} {'Nama':<20} {'Poli':<15} {'Dokter':<15} {'Selesai'}")
            print("  " + "-"*70)
            for d in hasil:
                print(f"  {d['id_pasien']:<6} {d['nama']:<20} {d['poli']:<15} {d['dokter']:<15} {d['waktu_selesai']}")
        else:
            print(f"\n  [!] Tidak ada riwayat dengan nama '{keyword}'.")

def update_pasien():
    print("\n" + "═"*45)
    print("  UPDATE DATA PASIEN")
    print("═"*45)
    id_update = input("  Masukkan ID Pasien yang akan diupdate: ").strip()
    data = baca_csv(FILE_ANTRIAN, HEADER_ANTRIAN)
    hasil = linear_search(data, id_update)

    if not hasil:
        print(f"  [!] Pasien '{id_update}' tidak ditemukan di antrian aktif.")
        return
    if hasil["status"] != "Menunggu":
        print(f"  [!] Pasien sudah selesai, tidak bisa diupdate.")
        return

    print(f"\n  Data saat ini:")
    print(f"  Nama    : {hasil['nama']}")
    print(f"  Poli    : {hasil['poli']}")
    print(f"  Keluhan : {hasil['keluhan']}")

    nama_baru    = input("\n  Nama baru    (Enter=skip): ").strip()
    keluhan_baru = input("  Keluhan baru (Enter=skip): ").strip()

    for d in data:
        if d["id_pasien"] == id_update and d["status"] == "Menunggu":
            if nama_baru:
                d["nama"] = nama_baru
            if keluhan_baru:
                d["keluhan"] = keluhan_baru
            break

    tulis_csv(FILE_ANTRIAN, HEADER_ANTRIAN, data)
    print(f"\n  ✓ Data pasien {id_update} berhasil diperbarui.")

def hapus_pasien(antrian_queue):
    print("\n" + "═"*45)
    print("  HAPUS PASIEN DARI ANTRIAN")
    print("═"*45)
    id_hapus = input("  Masukkan ID Pasien yang akan dihapus: ").strip()
    data = baca_csv(FILE_ANTRIAN, HEADER_ANTRIAN)
    hasil = linear_search(data, id_hapus)

    if not hasil:
        print(f"  [!] Pasien '{id_hapus}' tidak ditemukan.")
        return

    konfirmasi = input(f"  Yakin hapus {hasil['nama']} dari antrian? [y/n]: ").strip().lower()
    if konfirmasi != "y":
        print("  Dibatalkan.")
        return

    data_baru = [d for d in data if not (d["id_pasien"] == id_hapus and d["status"] == "Menunggu")]
    tulis_csv(FILE_ANTRIAN, HEADER_ANTRIAN, data_baru)

    # Rebuild queue
    while not antrian_queue.is_empty():
        antrian_queue.dequeue()
    aktif_baru = [d for d in data_baru if d["status"] == "Menunggu"]
    for d in bubble_sort(aktif_baru, "no_antrian"):
        antrian_queue.enqueue(d)

    print(f"  ✓ Pasien {hasil['nama']} berhasil dihapus dari antrian.")

def lihat_riwayat():
    print("\n" + "═"*75)
    print("  RIWAYAT KUNJUNGAN PASIEN")
    print("═"*75)
    riwayat = baca_csv(FILE_RIWAYAT, HEADER_RIWAYAT)
    if not riwayat:
        print("  Belum ada riwayat kunjungan.")
        return

    # Gunakan Linked List untuk traversal
    riwayat_list = LinkedList()
    for row in riwayat:
        riwayat_list.append(row)

    semua = riwayat_list.to_list()
    print(f"  {'ID':<6} {'Nama':<20} {'Poli':<13} {'Dokter':<15} {'Selesai'}")
    print("  " + "-"*70)
    for d in semua:
        print(f"  {d['id_pasien']:<6} {d['nama']:<20} {d['poli']:<13} {d['dokter']:<15} {d['waktu_selesai']}")
    print(f"\n  Total kunjungan: {len(semua)} pasien")


# ─────────────────────────────────────────────
#  HELPER
# ─────────────────────────────────────────────

DAFTAR_POLI = ["Umum", "Anak", "Gigi", "Mata", "Kandungan", "Jantung", "Saraf"]

def pilih_poli():
    print("  Pilih Poli:")
    for i, p in enumerate(DAFTAR_POLI, 1):
        print(f"    {i}. {p}")
    while True:
        try:
            idx = int(input("  Pilih [1-7]: ")) - 1
            if 0 <= idx < len(DAFTAR_POLI):
                return DAFTAR_POLI[idx]
        except ValueError:
            pass
        print("  [!] Pilihan tidak valid.")

def tampilkan_banner():
    print("\n" + "═"*50)
    print("     🏥  RS KASIH MUTIARA ")
    print("     Sistem Manajemen Antrian Pasien")
    print("═"*50)

def tampilkan_menu():
    print("\n  ┌─── MENU UTAMA ───────────────────────┐")
    print("  │  1. Daftarkan Pasien Baru            │")
    print("  │  2. Lihat Antrian Aktif              │")
    print("  │  3. Panggil Pasien Berikutnya        │")
    print("  │  4. Cari Pasien                      │")
    print("  │  5. Update Data Pasien               │")
    print("  │  6. Hapus Pasien dari Antrian        │")
    print("  │  7. Lihat Riwayat Kunjungan          │")
    print("  │  0. Keluar                           │")
    print("  └──────────────────────────────────────┘")


# ─────────────────────────────────────────────
#  MAIN PROGRAM
# ─────────────────────────────────────────────

def main():
    init_csv()

    # Load antrian aktif ke dalam Queue saat startup
    antrian_queue = Queue()
    data_awal = baca_csv(FILE_ANTRIAN, HEADER_ANTRIAN)
    aktif = [d for d in data_awal if d["status"] == "Menunggu"]
    for d in bubble_sort(aktif, "no_antrian"):
        antrian_queue.enqueue(d)

    tampilkan_banner()
    print(f"\n  ℹ  {antrian_queue.size()} pasien sedang dalam antrian.")

    while True:
        tampilkan_menu()
        pilihan = input("\n  Pilih menu: ").strip()

        if pilihan == "1":
            tambah_pasien(antrian_queue)
        elif pilihan == "2":
            lihat_antrian(antrian_queue)
        elif pilihan == "3":
            panggil_pasien(antrian_queue)
        elif pilihan == "4":
            cari_pasien()
        elif pilihan == "5":
            update_pasien()
        elif pilihan == "6":
            hapus_pasien(antrian_queue)
        elif pilihan == "7":
            lihat_riwayat()
        elif pilihan == "0":
            print("\n  Terima kasih! Semoga Lekas Sembuh. 👋\n")
            break
        else:
            print("\n  [!] Pilihan tidak valid, coba lagi.")

if __name__ == "__main__":
    main()
