import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox

MATKUL = ["Pilih", "Kalkulus", "Fisika", "Kimia", "Pemrograman", "Basis Data"]
FAKULTAS = ["Pilih", "Teknik", "Ekonomi dan  Bisnis", "Hukum", "Kedokteran", "Ilmu Budaya",
            "Ilmu Sosial dan Ilmu Politik", "Kesehatan Masyarakat", "Perikanan dan Ilmu Kelautan",
            "Peternakan dan Pertanian", "Psikologi", "Sains dan Matematika", "Vokasi", "Pasca Sarjana"]

class Sistem:
    def __init__(self,root):
        self.root = root
        self.root.title("Sistem Informasi Akademik")
        self.root.geometry("900x440")
        self.root.resizable(False, False)
        self.root.configure(bg="#f0f0f0")
        
        self.vars()
        self.init_db()
        self.create_widgets()
        self.load_tree()
        
    # ==== DataBase ====
    def vars(self):
        self.nim = tk.StringVar()
        self.nama = tk.StringVar()
        self.email = tk.StringVar()
        self.gender = tk.StringVar(value="Pilih")
        self.kontak = tk.StringVar()
        self.kota = tk.StringVar()
        self.fakultas = tk.StringVar(value="Pilih")
        self.prodi = tk.StringVar()
        self.nilai = tk.StringVar()
        self.cari = tk.StringVar()
        self.matkul_var = tk.StringVar(value="Pilih")
        
    def init_db(self):
        self.conn = sqlite3.connect("data.db")
        self.cursor = self.conn.cursor()
        self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS mahasiswa (
                    nim TEXT PRIMARY KEY,
                    nama TEXT,
                    email TEXT,
                    gender TEXT,
                    kontak TEXT,
                    kota TEXT,
                    fakultas TEXT,
                    prodi TEXT
                )
            """)
        self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS nilai (
                    nim TEXT,
                    matkul TEXT,
                    nilai REAL,
                    PRIMARY KEY(nim, matkul)
                )
            """)
        self.conn.commit()
        
    # ===== UI =====
    def create_widgets(self):
        # Judul
        tk.Label(self.root, text="Sistem Informasi Akademik UNDIP", font=("Arial", 16, "bold"), bg="#030acc", fg="white"
                ).place(x=0, y=8, width=900, height=26)
        
        # Label
        def label(text, x, y):
            tk.Label(self.root, text=text, font=("Arial", 11, "bold"), bg="#f0f0f0"
                     ).place(x=x, y=y)
       
       # Entry
        def entry(var, x, y, w):
            e = tk.Entry(self.root, textvariable=var, 
                         font=("Arial", 10),relief="solid", bd=1)
            e.place(x=x, y=y, width=w, height=22)
            return e
      
        # Kolom Kiri
        label("Nama", 10, 68)
        entry(self.nama, 113, 70, 150)
        label("NIM", 10, 98)
        entry(self.nim, 113, 100, 150)
        label("Email", 10, 128)
        entry(self.email, 113, 130, 150)
        label("Kontak", 10, 158)
        entry(self.kontak, 113, 160, 150)
        
        # Kolom Tengah
        label("Kota", 273, 68)
        entry(self.kota, 360, 70, 150)
        label("Fakultas", 273, 98)
        ttk.Combobox(self.root, textvariable=self.fakultas, values=FAKULTAS, state="readonly",
            font=("Arial", 10, "bold"), justify="center").place(x=360, y=100, width=150, height=22)
        label("Prodi", 273, 128)
        entry(self.prodi, 360, 130, 150)
        label("Gender", 273, 158)
        ttk.Combobox(self.root, textvariable=self.gender, values=("Pilih", "Laki-laki", "Perempuan"), state="readonly",
            font=("Arial", 10, "bold"), justify="center").place(x=360, y=160, width=150, height=22)
        
        # Tombol
        def button(text, color, x, cmd):
            tk.Button(self.root, text=text, bg=color, fg="white", font=("Arial", 11, "bold"), cursor="hand2", bd=0,
                      command=cmd, activebackground=color, activeforeground="white"
                      ).place(x=x, y=200, width=82, height=29)
            
        button("Simpan", "#4eef76", 43, self.simpan)
        button("Update", "#2da5dc", 173, self.update)
        button("Hapus", "#f54242", 303, self.hapus)
        button("Reset", "#474746", 433, self.reset)
        
        # Panel Kanan: Cari
        label("NIM", 542, 68) 
        entry(self.cari, 640, 70, 150)
        tk.Button(self.root, text="Cari", command=self.cari_data, bg="#2da5dc"
                  , fg="white", font=("Arial", 11, "bold"), cursor="hand2", bd=0).place(x=803, y=68, width=90, height=22)
        
        # Panel Kanan: Input Nilai
        label("Mata Kuliah", 541, 98)
        ttk.Combobox(self.root, textvariable=self.matkul_var, values=MATKUL, state="readonly", justify="center"
                    ).place(x=542, y=118, width=170, height=22)
        label("Nilai", 725, 98)
        entry(self.nilai, 725, 118, 60)
        tk.Button(self.root, text="Tambah Nilai", command=self.simpan_nilai, bg="#4eef76"
                  , fg="white", font=("Arial", 9, "bold"), cursor="hand2", bd=0).place(x=797, y=117, width=96, height=24)
        tk.Button(self.root, text="Hapus Nilai", command=self.hapus_nilai, bg="#f54242"
                  , fg="white", font=("Arial", 9, "bold"), cursor="hand2", bd=0).place(x=797, y=148, width=96, height=24)
        
        tk.Label(self.root, text="Daftar Nilai", bg="#f0f0f0", font=("Arial", 30, "bold")).place(x=570, y=190)
        
        # Treeview Nilai
        frame = tk.Frame(self.root, bg="#f0f0f0")
        frame.place(x=30, y=250, width=840, height=180)
        self.tree = ttk.Treeview(frame, columns=("Nama", "NIM", "Email", "Kontak"), show="tree headings")
        self.tree.heading("#0", text="Nama")
        self.tree.heading("#1", text="NIM")
        self.tree.heading("#2", text="Nilai")
        self.tree.heading("#3", text="Email")
        self.tree.heading("#4", text="Kontak")
        self.tree.column("#0", width=150, anchor="center")
        self.tree.column("#1", width=80, anchor="center")
        self.tree.column("#2", width=70, anchor="center")
        self.tree.column("#3", width=150, anchor="center")
        self.tree.column("#4", width=100, anchor="center")
        self.tree.tag_configure("avg", background="#f0f0f0",
                                font=("Arial", 9, "bold"))
        sb = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        self.tree.bind("<ButtonRelease-1>", self.on_click)
        
    # ==== Main Program ====
    def data(self):
        return (
            self.nim.get().strip(),
            self.nama.get().strip(),
            self.email.get().strip(),
            self.gender.get(),
            self.kontak.get().strip(),
            self.kota.get().strip(),
            self.fakultas.get().strip(),
            self.prodi.get().strip()
        )

    def cek_data(self, nim):
        return self.cursor.execute("SELECT 1 FROM mahasiswa WHERE nim=?", 
                                   (nim,)).fetchone() is not None
        
    # ==== CRUD Mahasiswa ==== 
    def simpan(self):
        d = self.data()
        if not d[0] or not d[1]:
            return messagebox.showerror("Error", "NIM dan Nama harus diisi!")
        if self.cek_data(d[0]):
            return messagebox.showerror("Error", "NIM sudah ada!")
        self.cursor.execute("Insert INTO mahasiswa VALUES(?,?,?,?,?,?,?,?)", d)
        self.conn.commit()
        self.load_tree()
        messagebox.showinfo("Sukses", "Data berhasil disimpan!")
        
    def update(self):
        d = self.data()
        if not self.cek_data(d[0]):
            return messagebox.showerror("Error", "Mahasiswa tidak ditemukan!")
        self.cursor.execute("UPDATE mahasiswa SET nama=?, email=?, gender=?, kontak=?, kota=?, fakultas=?, prodi=? WHERE nim=?", 
                           (d[1], d[2], d[3], d[4], d[5], d[6], d[7], d[0]))
        self.conn.commit()
        self.load_tree()
        messagebox.showinfo("Sukses", "Data berhasil diupdate!")
        
    def hapus(self):
        r = self.nim.get().strip()
        if not self.cek_data(r):
            return messagebox.showerror("Error", "Mahasiswa tidak ditemukan!")
        if messagebox.askyesno("Konfirmasi", "Apakah Anda yakin ingin menghapus data ini?"):
            self.cursor.execute("DELETE FROM nilai WHERE nim=?", (r,))
            self.cursor.execute("DELETE FROM mahasiswa WHERE nim=?", (r,))
            self.conn.commit()
            self.reset()
            self.load_tree()
            messagebox.showinfo("Sukses", "Data berhasil dihapus!")
            
    def reset(self):
        for v in [self.nim, self.nama, self.email, self.gender, self.kontak, 
                  self.kota, self.prodi, self.cari, self.matkul_var, self.nilai]:
            v.set("")
        self.gender.set("Pilih")
        self.fakultas.set("Pilih")
        self.matkul_var.set("Pilih")
        
    def fill(self, nim):
        row = self.cursor.execute("SELECT * FROM mahasiswa WHERE nim=?", 
                                  (nim,)).fetchone()
        if not row:
            return False
        self.nim.set(row[0])
        self.nama.set(row[1])
        self.email.set(row[2])
        self.gender.set(row[3])
        self.kontak.set(row[4])
        self.kota.set(row[5])
        self.fakultas.set(row[6])
        self.prodi.set(row[7])
        return True
    
    def cari_data(self):
        r = self.cari.get().strip()
        if self.fill(r):
            self.tree.item(r, open=True)
            self.tree.selection_set(r)
            self.tree.see(r)
        else:
            messagebox.showerror("Error", "Mahasiswa tidak ditemukan!")
            
    # ===== Nilai =====
    def simpan_nilai(self):
        d = self.data()
        matkul = self.matkul_var.get().strip()
        if not d[0] or not d[1]:
            return messagebox.showerror("Error", "NIM dan Nama harus diisi dulu!")
        if not matkul:
            return messagebox.showerror("Error", "Pilih Mata Kuliah")
        try:
            score = float(self.nilai.get().replace(",", "."))
            if not (0 <= score <= 100):
                raise ValueError
        except ValueError:
            return messagebox.showerror("Error", "Nilai harus berupa angka antara 0 dan 100!")
        
        if not self.cek_data(d[0]):
            self.cursor.execute("INSERT INTO mahasiswa VALUES(?,?,?,?,?,?,?,?)", d)
        self.cursor.execute("INSERT OR REPLACE INTO nilai VALUES(?,?,?)", (d[0], matkul, score))
        self.conn.commit()
        self.load_tree()
        self.tree.item(d[0], open=True)
        self.matkul_var.set("")
        self.nilai.set("")
        
    def hapus_nilai(self):
        sel = self.tree.focus()
        if "|" not in sel or sel.endswith("|avg"):
            return messagebox.showerror("Error", "Pilih nilai yang ingin dihapus!")
        nim, matkul = sel.split("|", 1)
        self.cursor.execute("DELETE FROM nilai WHERE nim=? AND matkul=?", (nim, matkul))
        self.conn.commit()
        self.load_tree()
        self.tree.item(nim, open=True)
        
    # ==== Treeview ====
    def load_tree(self):
        opened = {i for i in self.tree.get_children()
                 if self.tree.item(i, "open")}
        self.tree.delete(*self.tree.get_children())
        for nim, nama, email, kontak in self.cursor.execute(
                "SELECT nim, nama, email, kontak FROM mahasiswa ORDER BY nama").fetchall():

            nilai = self.cursor.execute(
                "SELECT matkul, nilai FROM nilai WHERE nim=? ORDER BY matkul",
                (nim,)).fetchall()

            if nilai:
                avg = sum(float(score) for _, score in nilai) / len(nilai)
                rata_str = f"{avg:.2f}"
            else:
                rata_str = "-"

            self.tree.insert("", tk.END, iid=nim, text=nama,
                            values=(nim, rata_str, email, kontak),
                            open=nim in opened)

            if nilai:
                for matkul, score in nilai:
                    self.tree.insert(nim, tk.END, iid=f"{nim}|{matkul}",
                                    text="    " + matkul,
                                    values=("", f"{float(score):g}"))
                self.tree.insert(nim, tk.END, iid=f"{nim}|avg",
                                text="   Rata-rata", values=("", rata_str),
                                tags=("avg",))
                
    def on_click(self, event):
        item = self.tree.identify_row(event.y)
        if not item or "|" in item:
            return
        if "indicator" not in self.tree.identify_element(event.x, event.y):
            self.tree.item(item, open=not self.tree.item(item, "open"))
            self.fill(item)

if __name__ == "__main__":
    root = tk.Tk()
    Sistem(root)
    root.mainloop()