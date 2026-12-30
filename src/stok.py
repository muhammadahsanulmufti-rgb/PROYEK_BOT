import json
import os

FILE = "stok.json"

def baca():
    if not os.path.exists(FILE):
        return {}
    with open(FILE) as f:
        return json.load(f)

def simpan(data):
    with open(FILE, "w") as f:
        json.dump(data, f, indent=2)

def atur_stok(nama, jumlah):
    data = baca()
    data[nama] = jumlah
    simpan(data)

def hapus_stok(nama):
    data = baca()
    if nama in data:
        del data[nama]
        simpan(data)

if __name__ == "__main__":
    atur_stok("frame metal", 8)
    atur_stok("softlens bulanan", 20)
    print(baca())
    hapus_stok("softlens bulanan")
    print(baca())