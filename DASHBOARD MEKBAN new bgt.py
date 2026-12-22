"""Dashboard Mekanika Bahan (Streamlit + Plotly).
Rumus perhitungan dipertahankan dari Pempro_UAS_FIX.py; bagian bawah file = tampilan dashboard."""
import math
import numpy as np

# ------------------------------------------------------------------
# DAFTAR MATERIAL & TEGANGAN IZIN (ALLOWABLE STRESS)
#   SNI 1729 (Baja), SNI 2847 (Beton), SNI 7973 (Kayu), Aluminium
# ------------------------------------------------------------------
KATALOG_MATERIAL = {
    1: {
        "nama": "Baja Struktural BJ 37 (SNI 1729)",
        "E": 200000.0,
        "fy": 240.0,
        "sigma_izin_tarik": 0.60 * 240.0,   # 144.0 MPa (ASD 0.60 Fy)
        "sigma_izin_tekan": 0.60 * 240.0,   # 144.0 MPa
        "ket": "ASD 0.60 Fy (Fy = 240 MPa)"
    },
    2: {
        "nama": "Baja Struktural BJ 41 (SNI 1729)",
        "E": 200000.0,
        "fy": 250.0,
        "sigma_izin_tarik": 0.60 * 250.0,   # 150.0 MPa
        "sigma_izin_tekan": 0.60 * 250.0,   # 150.0 MPa
        "ket": "ASD 0.60 Fy (Fy = 250 MPa)"
    },
    3: {
        "nama": "Aluminium Paduan 6061-T6",
        "E": 70000.0,
        "fy": 240.0,
        "sigma_izin_tarik": 0.60 * 240.0,   # 144.0 MPa
        "sigma_izin_tekan": 0.60 * 240.0,   # 144.0 MPa
        "ket": "ASD 0.60 Fy (Fy = 240 MPa)"
    },
    4: {
        "nama": "Beton Normal f'c 20 MPa (SNI 2847)",
        "E": 4700.0 * math.sqrt(20),
        "fy": None,
        "sigma_izin_tarik": 0.62 * math.sqrt(20),  # modulus keruntuhan fr = 2.77 MPa
        "sigma_izin_tekan": 0.45 * 20.0,           # 9.00 MPa (batas tekan layan 0.45 f'c)
        "ket": "Tekan layan 0.45 f'c, Tarik fr = 0.62√f'c"
    },
    5: {
        "nama": "Beton Normal f'c 25 MPa (SNI 2847)",
        "E": 4700.0 * math.sqrt(25),
        "fy": None,
        "sigma_izin_tarik": 0.62 * math.sqrt(25),  # 3.10 MPa
        "sigma_izin_tekan": 0.45 * 25.0,           # 11.25 MPa
        "ket": "Tekan layan 0.45 f'c, Tarik fr = 0.62√f'c"
    },
    6: {
        "nama": "Beton Normal f'c 30 MPa (SNI 2847)",
        "E": 4700.0 * math.sqrt(30),
        "fy": None,
        "sigma_izin_tarik": 0.62 * math.sqrt(30),  # 3.40 MPa
        "sigma_izin_tekan": 0.45 * 30.0,           # 13.50 MPa
        "ket": "Tekan layan 0.45 f'c, Tarik fr = 0.62√f'c"
    },
    7: {
        "nama": "Beton Normal f'c 35 MPa (SNI 2847)",
        "E": 4700.0 * math.sqrt(35),
        "fy": None,
        "sigma_izin_tarik": 0.62 * math.sqrt(35),  # 3.67 MPa
        "sigma_izin_tekan": 0.45 * 35.0,           # 15.75 MPa
        "ket": "Tekan layan 0.45 f'c, Tarik fr = 0.62√f'c"
    },
    8: {
        "nama": "Kayu Mutu E10 - Mahoni/Meranti (SNI 7973)",
        "E": 10000.0,
        "fy": None,
        "sigma_izin_tarik": 9.0,
        "sigma_izin_tekan": 9.0,
        "ket": "Tegangan lentur acuan Fb = 9.0 MPa"
    },
    9: {
        "nama": "Kayu Mutu E13 - Kamper/Kruing (SNI 7973)",
        "E": 13000.0,
        "fy": None,
        "sigma_izin_tarik": 12.0,
        "sigma_izin_tekan": 12.0,
        "ket": "Tegangan lentur acuan Fb = 12.0 MPa"
    },
    10: {
        "nama": "Kayu Mutu E16 - Bangkirai/Jati (SNI 7973)",
        "E": 16000.0,
        "fy": None,
        "sigma_izin_tarik": 15.0,
        "sigma_izin_tekan": 15.0,
        "ket": "Tegangan lentur acuan Fb = 15.0 MPa"
    },
    11: {
        "nama": "Kayu Mutu E20 - Ulin/Merbau (SNI 7973)",
        "E": 20000.0,
        "fy": None,
        "sigma_izin_tarik": 19.0,
        "sigma_izin_tekan": 19.0,
        "ket": "Tegangan lentur acuan Fb = 19.0 MPa"
    },
}


# ------------------------------------------------------------------
# FUNGSI ALLOWABLE STRESS (TEGANGAN IZIN) UNTUK SEMUA JENIS PENAMPANG
# ------------------------------------------------------------------
def hitung_allowable_stress(jenis, info_material):
    """
    Menghitung parameter allowable stress (tegangan izin tarik & tekan)
    untuk semua jenis penampang (1 s.d. 6).
      - Jenis 1, 2, 3, 6 (Homogen: Persegi, Balok I, Balok T, Persegi Hollow)
      - Jenis 4 (Komposit 2 lapis)
      - Jenis 5 (Beton Bertulang - Ultimit SNI 2847)
    """
    if jenis in (1, 2, 3, 6):
        return {
            "metode": "Allowable Stress Design (ASD)",
            "nama_material": info_material.get("nama", "Material Homogen"),
            "izin_tarik": float(info_material["sigma_izin_tarik"]),
            "izin_tekan": float(info_material["sigma_izin_tekan"]),
            "keterangan": info_material.get("ket", "")
        }

    elif jenis == 4:
        m1 = info_material["mat1"]
        m2 = info_material["mat2"]
        return {
            "metode": "Allowable Stress Design (Komposit 2 Lapis)",
            "mat1": {
                "nama": m1.get("nama", "Material 1"),
                "izin_tarik": float(m1["sigma_izin_tarik"]),
                "izin_tekan": float(m1["sigma_izin_tekan"]),
                "ket": m1.get("ket", "")
            },
            "mat2": {
                "nama": m2.get("nama", "Material 2"),
                "izin_tarik": float(m2["sigma_izin_tarik"]),
                "izin_tekan": float(m2["sigma_izin_tekan"]),
                "ket": m2.get("ket", "")
            }
        }

    elif jenis == 5:
        rc = info_material
        return {
            "metode": "Kekuatan Ultimit SNI 2847:2019 (Strength Design)",
            "izin_tekan_beton": 0.85 * rc["fc"],
            "izin_tarik_baja": rc["fy"],
            "izin_tekan_baja": rc["fy"],
            "kapasitas_desain_phiMn": rc["phi_Mn"] / 1e6,
            "momen_rencana_Mu": rc["Mu"] / 1e6,
            "regangan_tarik_min_daktail": rc["ey"] + 0.003
        }

    raise ValueError("Jenis penampang tidak dikenali.")


# ------------------------------------------------------------------
# FUNGSI STATUS KEAMANAN UNTUK SEMUA JENIS PENAMPANG
# ------------------------------------------------------------------
def evaluasi_status_keamanan(jenis, data, hasil, allow_info, segmen=None, yb=None, Ix=None):
    """
    Mengevaluasi status keamanan (AMAN / TIDAK AMAN), rasio tegangan/kapasitas (DCR),
    dan faktor keamanan (Safety Factor) untuk semua jenis penampang (1 s.d. 6).
    """
    M = data[-1] * 1e6  # kN.m -> N.mm
    detail = []

    if jenis in (1, 2, 3, 6):
        H = max(s["y1"] for s in segmen)
        s_bawah = float(sigma_lentur(0.0, 1.0, M, yb, Ix))
        s_atas = float(sigma_lentur(H, 1.0, M, yb, Ix))

        for lokasi, sg in (("Serat Bawah", s_bawah), ("Serat Atas", s_atas)):
            if sg >= 0:
                jenis_teg = "Tarik"
                izin = allow_info["izin_tarik"]
            else:
                jenis_teg = "Tekan"
                izin = allow_info["izin_tekan"]

            aktual = abs(sg)
            dcr = aktual / izin if izin > 0 else float("inf")
            sf = izin / aktual if aktual > 0 else float("inf")
            ok = aktual <= izin + 1e-9
            detail.append({
                "komponen": f"{lokasi} ({jenis_teg})",
                "aktual": aktual,
                "izin": izin,
                "satuan": "MPa",
                "dcr": dcr,
                "sf": sf,
                "aman": ok
            })

    elif jenis == 4:
        s1 = segmen[0]
        s2 = segmen[1]
        titik_cek = [
            ("Mat. 1 - Serat Bawah", s1["y0"], s1["faktor"], allow_info["mat1"]),
            ("Mat. 1 - Antarmuka", s1["y1"], s1["faktor"], allow_info["mat1"]),
            ("Mat. 2 - Antarmuka", s2["y0"], s2["faktor"], allow_info["mat2"]),
            ("Mat. 2 - Serat Atas", s2["y1"], s2["faktor"], allow_info["mat2"]),
        ]
        for label, y_pos, faktor, mat_izin in titik_cek:
            sg = float(sigma_lentur(y_pos, faktor, M, yb, Ix))
            if sg >= 0:
                jenis_teg = "Tarik"
                izin = mat_izin["izin_tarik"]
            else:
                jenis_teg = "Tekan"
                izin = mat_izin["izin_tekan"]

            aktual = abs(sg)
            dcr = aktual / izin if izin > 0 else float("inf")
            sf = izin / aktual if aktual > 0 else float("inf")
            ok = aktual <= izin + 1e-9
            detail.append({
                "komponen": f"{label} ({jenis_teg})",
                "aktual": aktual,
                "izin": izin,
                "satuan": "MPa",
                "dcr": dcr,
                "sf": sf,
                "aman": ok
            })

    elif jenis == 5:
        rc = hasil[7]
        Mu_kNm = rc["Mu"] / 1e6
        phiMn_kNm = rc["phi_Mn"] / 1e6
        dcr_momen = Mu_kNm / phiMn_kNm if phiMn_kNm > 0 else float("inf")
        sf_momen = phiMn_kNm / Mu_kNm if Mu_kNm > 0 else float("inf")
        detail.append({
            "komponen": "Kapasitas Lentur Desain (Mu vs φMn)",
            "aktual": Mu_kNm,
            "izin": phiMn_kNm,
            "satuan": "kN.m",
            "dcr": dcr_momen,
            "sf": sf_momen,
            "aman": Mu_kNm <= phiMn_kNm + 1e-9
        })

        detail.append({
            "komponen": "Kelelehan Baja Tarik (εt vs εy)",
            "aktual": rc["et"],
            "izin": rc["ey"],
            "satuan": "regangan",
            "dcr": rc["ey"] / rc["et"] if rc["et"] > 0 else float("inf"),
            "sf": rc["et"] / rc["ey"] if rc["ey"] > 0 else float("inf"),
            "aman": rc["tarik_leleh"]
        })

        As_min_1 = (0.25 * math.sqrt(rc["fc"]) / rc["fy"]) * rc["b"] * rc["d"]
        As_min_2 = (1.4 / rc["fy"]) * rc["b"] * rc["d"]
        As_min = max(As_min_1, As_min_2)
        detail.append({
            "komponen": "Luas Tulangan Tarik Min. (As vs As,min)",
            "aktual": rc["As"],
            "izin": As_min,
            "satuan": "mm²",
            "dcr": As_min / rc["As"] if rc["As"] > 0 else float("inf"),
            "sf": rc["As"] / As_min if As_min > 0 else float("inf"),
            "aman": rc["As"] >= As_min - 1e-9
        })

    aman_total = all(item["aman"] for item in detail)
    if jenis == 5:
        dcr_maks = detail[0]["dcr"]
        sf_min = detail[0]["sf"]
    else:
        dcr_maks = max(item["dcr"] for item in detail)
        sf_min = min(item["sf"] for item in detail)

    return {
        "aman": aman_total,
        "status": "AMAN" if aman_total else "TIDAK AMAN",
        "dcr_maks": dcr_maks,
        "safety_factor": sf_min,
        "detail": detail
    }


def hitung_penampang(jenis, data):
    if jenis == 1:  # Persegi Pejal
        b, h, M_kNm = data
        A = b * h
        xb = b / 2
        yb = h / 2
        Ix = (b * h**3) / 12
        Iy = (h * b**3) / 12

        M = M_kNm * 1e6  # kN.m -> N.mm
        sigma_bawah = (M * yb) / Ix
        sigma_atas = (M * (h - yb)) / Ix
        return A, xb, yb, Ix, Iy, sigma_bawah, sigma_atas

    elif jenis == 2:  # Balok I
        B, H, tf, tw, M_kNm = data
        A1 = B * tf
        A2 = tw * (H - 2 * tf)
        A = 2 * A1 + A2
        xb = B / 2
        yb = H / 2
        Ix = (B * H**3 - (B - tw) * (H - 2 * tf) ** 3) / 12
        Iy = (2 * tf * B**3 + (H - 2 * tf) * tw**3) / 12

        M = M_kNm * 1e6
        sigma_bawah = (M * yb) / Ix
        sigma_atas = (M * (H - yb)) / Ix
        return A, xb, yb, Ix, Iy, sigma_bawah, sigma_atas

    elif jenis == 3:  # Balok T (sayap di atas)
        bf, tf, tw, hw, M_kNm = data
        A1 = bf * tf
        A2 = tw * hw
        A = A1 + A2
        H_total = hw + tf
        y1 = hw + tf / 2
        y2 = hw / 2
        xb = bf / 2
        yb = (A1 * y1 + A2 * y2) / A
        Ix = (
            (bf * tf**3) / 12 + A1 * (y1 - yb) ** 2
            + (tw * hw**3) / 12 + A2 * (y2 - yb) ** 2
        )
        Iy = (tf * bf**3 + hw * tw**3) / 12

        M = M_kNm * 1e6
        sigma_bawah = (M * yb) / Ix
        sigma_atas = (M * (H_total - yb)) / Ix
        return A, xb, yb, Ix, Iy, sigma_bawah, sigma_atas

    elif jenis == 4:  # Penampang Transformasi (Komposit 2 Lapis)
        b1, h1, E1, b2, h2, E2, M_kNm = data
        n = E2 / E1
        b2_tr = n * b2

        A1 = b1 * h1
        A2 = b2_tr * h2
        A = A1 + A2
        H_total = h1 + h2

        y1 = h1 / 2
        y2 = h1 + (h2 / 2)

        xb = b1 / 2
        yb = (A1 * y1 + A2 * y2) / A

        Ix = (
            (b1 * h1**3) / 12 + A1 * (y1 - yb) ** 2
            + (b2_tr * h2**3) / 12 + A2 * (y2 - yb) ** 2
        )
        Iy = (h1 * b1**3 + h2 * b2_tr**3) / 12

        M = M_kNm * 1e6
        c1 = yb
        c2 = H_total - yb
        sigma_1 = (M * c1) / Ix
        sigma_2 = n * (M * c2) / Ix
        return A, xb, yb, Ix, Iy, n, sigma_1, sigma_2

    elif jenis == 5:  # Beton Bertulang (Analisis Kekuatan Ultimit - SNI 2847:2019)
        r = analisis_rc_ultimit(data)
        yb = r["yb"]
        Ix = r["Ix"]
        sigma_c = -0.85 * r["fc"]   # tegangan tekan blok ekuivalen beton (MPa)
        sigma_st = r["fs"]          # tegangan tarik baja ultimit (MPa)
        return r["A"], r["b"] / 2, yb, Ix, r["Iy"], sigma_c, sigma_st, r

    elif jenis == 6:  # Persegi Hollow (RHS / SHS - Rectangular/Square Hollow Section)
        B, H, t, M_kNm = data
        bi = B - 2 * t
        hi = H - 2 * t
        A = B * H - bi * hi
        xb = B / 2
        yb = H / 2
        Ix = (B * H**3 - bi * hi**3) / 12
        Iy = (H * B**3 - hi * bi**3) / 12

        M = M_kNm * 1e6  # kN.m -> N.mm
        sigma_bawah = (M * yb) / Ix
        sigma_atas = (M * (H - yb)) / Ix
        return A, xb, yb, Ix, Iy, sigma_bawah, sigma_atas


# ------------------------------------------------------------------
# ANALISIS BETON BERTULANG METODE KEKUATAN ULTIMIT (SNI 2847:2019)
# ------------------------------------------------------------------
def analisis_rc_ultimit(data):
    b, h, dp, fc, fy, nt, dt, nc, dc, Mu_kNm = data
    Es = 200000.0
    ecu = 0.003

    As = nt * math.pi * dt**2 / 4.0
    Asc = nc * math.pi * dc**2 / 4.0
    d = h - dp
    Mu = Mu_kNm * 1e6  # kN.m -> N.mm

    if fc <= 28.0:
        beta1 = 0.85
    elif fc >= 55.0:
        beta1 = 0.65
    else:
        beta1 = 0.85 - 0.05 * (fc - 28.0) / 7.0

    ey = fy / Es

    def selisih_gaya(c):
        a_val = beta1 * c
        et_val = ecu * (d - c) / c
        fs_val = max(-fy, min(fy, et_val * Es))

        if Asc > 0:
            esc_val = ecu * (c - dp) / c
            fsc_val = max(-fy, min(fy, esc_val * Es))
            fsc_eff = (fsc_val - 0.85 * fc) if a_val >= dp else fsc_val
        else:
            esc_val = 0.0
            fsc_val = 0.0
            fsc_eff = 0.0

        Cc_val = 0.85 * fc * a_val * b
        Cs_val = Asc * fsc_eff
        Ts_val = As * fs_val
        return (Cc_val + Cs_val) - Ts_val

    c_low = 1e-6
    c_high = h * 2.0
    for _ in range(100):
        c_mid = 0.5 * (c_low + c_high)
        if selisih_gaya(c_mid) < 0:
            c_low = c_mid
        else:
            c_high = c_mid

    c = 0.5 * (c_low + c_high)
    a = beta1 * c

    et = ecu * (d - c) / c
    fs = max(-fy, min(fy, et * Es))
    tarik_leleh = et >= ey

    if Asc > 0:
        esc = ecu * (c - dp) / c
        fsc = max(-fy, min(fy, esc * Es))
        tekan_leleh = abs(esc) >= ey
        fsc_eff = (fsc - 0.85 * fc) if a >= dp else fsc
    else:
        esc = 0.0
        fsc = 0.0
        tekan_leleh = False
        fsc_eff = 0.0

    Cc = 0.85 * fc * a * b
    Cs = Asc * fsc_eff
    Ts = As * fs

    et_tarik_kendali = ey + 0.003
    if et >= et_tarik_kendali:
        phi = 0.90
        kategori_regangan = "Terkendali Tarik (Daktail)"
    elif et <= ey:
        phi = 0.65
        kategori_regangan = "Terkendali Tekan (Getas)"
    else:
        phi = 0.65 + 0.25 * (et - ey) / 0.003
        kategori_regangan = "Zona Transisi"

    Mn = Cc * (d - a / 2.0) + Cs * (d - dp)
    phi_Mn = phi * Mn
    aman = phi_Mn >= Mu

    yb = h - c
    y_blok_bawah = h - a
    A_bruto = b * h
    Ix_bruto = b * h**3 / 12.0
    Iy_bruto = h * b**3 / 12.0

    return dict(
        b=b, h=h, dp=dp, d=d, fc=fc, fy=fy, Es=Es, ecu=ecu, ey=ey,
        beta1=beta1, As=As, Asc=Asc, Mu=Mu,
        c=c, a=a, yb=yb, y_blok_bawah=y_blok_bawah,
        et=et, fs=fs, tarik_leleh=tarik_leleh,
        esc=esc, fsc=fsc, fsc_eff=fsc_eff, tekan_leleh=tekan_leleh,
        Cc=Cc, Cs=Cs, Ts=Ts,
        phi=phi, kategori_regangan=kategori_regangan,
        Mn=Mn, phi_Mn=phi_Mn, aman=aman,
        A=A_bruto, Ix=Ix_bruto, Iy=Iy_bruto,
        y_t=dp, y_c=h - dp
    )


# ------------------------------------------------------------------
# VALIDASI INPUT
# ------------------------------------------------------------------
def validasi(jenis, data):
    """Mengembalikan pesan error (str) atau None bila data valid."""
    if jenis == 5:
        b, h, dp, fc, fy, nt, dt, nc, dc, M_kNm = data
        if min(b, h, dp, fc, fy, dt) <= 0:
            return "b, h, dp, f'c, fy, dan diameter tulangan tarik harus > 0."
        if nt < 1:
            return "Jumlah tulangan tarik minimal 1."
        if nc < 0 or (nc > 0 and dc <= 0):
            return "Data tulangan tekan tidak valid."
        if dp >= h / 2:
            return "Jarak pusat tulangan ke tepi (dp) harus lebih kecil dari h/2."
        if M_kNm <= 0:
            return "Untuk beton bertulang, momen rencana Mu harus > 0 (tulangan tarik di bawah)."
        return None
    dim = data[:-1]
    if any(v <= 0 for v in dim):
        return "Semua dimensi / modulus harus > 0."
    if jenis == 2:
        B, H, tf, tw, _ = data
        if 2 * tf >= H:
            return "Tebal sayap: 2*tf harus lebih kecil dari H."
        if tw >= B:
            return "Tebal badan tw harus lebih kecil dari lebar B."
    if jenis == 6:
        B, H, t, _ = data
        if 2 * t >= B:
            return "Tebal dinding (2*t) harus lebih kecil dari lebar luar B."
        if 2 * t >= H:
            return "Tebal dinding (2*t) harus lebih kecil dari tinggi luar H."
    return None


# ------------------------------------------------------------------
# GEOMETRI: potongan-potongan persegi (y dari sisi bawah)
# ------------------------------------------------------------------
def susun_segmen(jenis, data):
    if jenis == 1:
        b, h, _ = data
        return [dict(y0=0, y1=h, b=b, faktor=1.0, mat=0)]
    if jenis == 2:
        B, H, tf, tw, _ = data
        return [dict(y0=0, y1=tf, b=B, faktor=1.0, mat=0),
                dict(y0=tf, y1=H - tf, b=tw, faktor=1.0, mat=0),
                dict(y0=H - tf, y1=H, b=B, faktor=1.0, mat=0)]
    if jenis == 3:
        bf, tf, tw, hw, _ = data
        return [dict(y0=0, y1=hw, b=tw, faktor=1.0, mat=0),
                dict(y0=hw, y1=hw + tf, b=bf, faktor=1.0, mat=0)]
    if jenis == 5:
        r = analisis_rc_ultimit(data)
        return [dict(y0=r["y_blok_bawah"], y1=r["h"], b=r["b"], faktor=1.0, mat=0)]
    if jenis == 6:  # Persegi Hollow: sayap bawah (t), 2 dinding vertikal (2*t), sayap atas (t)
        B, H, t, _ = data
        return [dict(y0=0, y1=t, b=B, faktor=1.0, mat=0),
                dict(y0=t, y1=H - t, b=2 * t, faktor=1.0, mat=0),
                dict(y0=H - t, y1=H, b=B, faktor=1.0, mat=0)]
    b1, h1, E1, b2, h2, E2, _ = data
    return [dict(y0=0, y1=h1, b=b1, faktor=1.0, mat=0),
            dict(y0=h1, y1=h1 + h2, b=b2, faktor=E2 / E1, mat=1)]


def susun_baja(jenis, data):
    if jenis != 5:
        return []
    r = analisis_rc_ultimit(data)
    _, h, dp, _, _, nt, dt, nc, dc, _ = data
    baja = [dict(y=dp, A=r["As"], faktor=1.0, sigma=r["fs"], jumlah=nt, dia=dt)]
    if nc > 0:
        baja.append(dict(y=h - dp, A=r["Asc"], faktor=1.0, sigma=-r["fsc"], jumlah=nc, dia=dc))
    return baja


def posisi_tulangan(n, b, dp):
    if n == 1:
        return [0.0]
    return list(np.linspace(-(b / 2 - dp), b / 2 - dp, n))


def sigma_lentur(y, faktor, M, yb, Ix):
    """sigma = -M (y - yb) / Ix * faktor   (tarik +, tekan -)"""
    return -M * (np.asarray(y, dtype=float) - yb) / Ix * faktor


_trapz = getattr(np, 'trapezoid', None) or np.trapz


# ------------------------------------------------------------------
# VERIFIKASI: keseimbangan gaya dan momen
# ------------------------------------------------------------------
def verifikasi(segmen, M, yb, Ix, baja=None, rc=None):
    if rc is not None:
        N_tot = (rc["Cc"] + rc["Cs"]) - rc["Ts"]
        M_tot = rc["Mn"]
        gaya_abs = abs(rc["Cc"]) + abs(rc["Cs"]) + abs(rc["Ts"])
        return N_tot, M_tot, gaya_abs

    N_tot, M_tot, gaya_abs = 0.0, 0.0, 0.0
    for s in segmen:
        y = np.linspace(s["y0"], s["y1"], 4001)
        sg = sigma_lentur(y, s["faktor"], M, yb, Ix)
        N_tot += _trapz(sg * s["b"], y)
        M_tot += _trapz(-sg * (y - yb) * s["b"], y)
        gaya_abs += _trapz(np.abs(sg) * s["b"], y)
    for st in (baja or []):
        sg_s = float(sigma_lentur(st["y"], st["faktor"], M, yb, Ix))
        sg_c = 0.0
        for s in segmen:
            if s["y0"] <= st["y"] <= s["y1"]:
                sg_c = float(sigma_lentur(st["y"], s["faktor"], M, yb, Ix))
                break
        d_sg = sg_s - sg_c
        N_tot += d_sg * st["A"]
        M_tot += -d_sg * (st["y"] - yb) * st["A"]
        gaya_abs += abs(d_sg) * st["A"]
    return N_tot, M_tot, gaya_abs

# ==================================================================
# ====================  DASHBOARD STREAMLIT  =======================
#   Jalankan dengan:  streamlit run Pempro_UAS_Dashboard.py
# ==================================================================
import inspect
import pandas as pd
import streamlit as st
import plotly.graph_objects as go
from plotly.subplots import make_subplots

st.set_page_config(page_title="Dashboard Mekanika Bahan", layout="wide")

JENIS = {1: "Persegi", 2: "Balok I", 3: "Balok T",
         4: "Komposit 2 Lapis (Transformasi)",
         5: "Beton Bertulang (Ultimit SNI 2847)", 6: "Persegi Hollow (RHS/SHS)"}
MERAH, BIRU, HIJAU = "rgba(220,50,50,0.35)", "rgba(50,90,220,0.35)", "#2e7d32"


def tampil(fig, **kw):
    """Kompatibel dengan Streamlit lama (use_container_width) maupun baru (width)."""
    if "width" in inspect.signature(st.plotly_chart).parameters:
        st.plotly_chart(fig, width="stretch", **kw)
    else:
        st.plotly_chart(fig, use_container_width=True, **kw)


# ------------------------------------------------------------------
# INPUT (SIDEBAR)
# ------------------------------------------------------------------
st.sidebar.title("Input Perhitungan")
jenis = st.sidebar.selectbox("Jenis penampang", list(JENIS),
                             format_func=lambda k: f"{k}. {JENIS[k]}")
K = f"j{jenis}"


def num(label, val, lo=0.1, step=1.0, tag=None):
    return float(st.sidebar.number_input(label, min_value=float(lo), value=float(val),
                                         step=float(step), key=f"{K}_{tag or label}"))


def num_int(label, val, lo=0):
    return int(st.sidebar.number_input(label, min_value=lo, value=int(val), step=1,
                                       key=f"{K}_{label}"))


def pilih_mat(judul, tag, custom=True, default=1):
    opsi = list(KATALOG_MATERIAL) + ([12] if custom else [])
    k = st.sidebar.selectbox(judul, opsi, index=opsi.index(default), key=f"{K}_{tag}",
                             format_func=lambda x: (f"{x}. {KATALOG_MATERIAL[x]['nama']}"
                                                    if x in KATALOG_MATERIAL else "12. Input manual (custom)"))
    if k in KATALOG_MATERIAL:
        m = KATALOG_MATERIAL[k]
        st.sidebar.caption(f"E = {m['E']:,.0f} MPa · σ izin: +{m['sigma_izin_tarik']:.2f} / "
                           f"−{m['sigma_izin_tekan']:.2f} MPa")
        return m
    nama = st.sidebar.text_input("Nama material", "Material Custom", key=f"{K}_{tag}n")
    return {"nama": nama, "E": None, "fy": None, "ket": "Input manual pengguna",
            "sigma_izin_tarik": num("Tegangan izin TARIK (MPa)", 150.0, 0.01, tag=f"{tag}t"),
            "sigma_izin_tekan": num("Tegangan izin TEKAN (MPa)", 150.0, 0.01, tag=f"{tag}c")}


mat = None
if jenis in (1, 2, 3, 6):
    mat = pilih_mat("Material", "mat")
    st.sidebar.subheader("Dimensi")
if jenis == 1:
    data = [num("Lebar b (mm)", 300), num("Tinggi h (mm)", 500)]
elif jenis == 2:
    data = [num("Lebar sayap B (mm)", 200), num("Tinggi H (mm)", 400),
            num("Tebal sayap tf (mm)", 16), num("Tebal badan tw (mm)", 10)]
elif jenis == 3:
    data = [num("Lebar sayap bf (mm)", 400), num("Tebal sayap tf (mm)", 60),
            num("Tebal badan tw (mm)", 80), num("Tinggi badan hw (mm)", 300)]
elif jenis == 4:
    st.sidebar.subheader("Masukkan dimensi dan mutu")
    st.sidebar.subheader("Material 1 (bawah / acuan)")
    m1 = pilih_mat("Material 1", "m1", custom=False, default=10)
    b1, h1 = num("Lebar b1 (mm)", 100), num("Tinggi h1 (mm)", 200)
    st.sidebar.subheader("Material 2 (atas)")
    m2 = pilih_mat("Material 2", "m2", custom=False, default=1)
    b2, h2 = num("Lebar b2 (mm)", 100), num("Tinggi h2 (mm)", 10)
    data, mat = [b1, h1, m1["E"], b2, h2, m2["E"]], (m1, m2)
elif jenis == 5:
    st.sidebar.subheader("Dimensi & Mutu")
    b, h = num("Lebar balok b (mm)", 300), num("Tinggi balok h (mm)", 500)
    dp = num("Jarak pusat tulangan ke tepi dp (mm)", 60)
    fc, fy = num("Mutu beton f'c (MPa)", 25), num("Mutu baja fy (MPa)", 400)
    st.sidebar.subheader("Tulangan")
    nt, dt = num_int("Jumlah tulangan TARIK", 4, 1), num("Diameter tarik (mm)", 22)
    nc, dc = num_int("Jumlah tulangan TEKAN", 2, 0), num("Diameter tekan (mm)", 16, 0.0)
    data = [b, h, dp, fc, fy, nt, dt, nc, dc]
else:
    data = [num("Lebar luar B (mm)", 200), num("Tinggi luar H (mm)", 300),
            num("Tebal dinding t (mm)", 8)]

DEF_M = {1: 100, 2: 150, 3: 50, 4: 10, 5: 200, 6: 60}
KM = f"{K}_M"
st.session_state.setdefault(KM, float(DEF_M[jenis]))


def set_momen(v):
    st.session_state[KM] = max(0.001, float(v))


def kali_momen(f):
    set_momen(st.session_state[KM] * f)


def ke_momen_izin():
    v = st.session_state.get(f"{K}_izin", float("inf"))
    if math.isfinite(v):
        set_momen(math.floor(v * 1000) / 1000)


st.markdown("""<style>
.stButton button, .stDownloadButton button {border-radius: 999px; transition: transform .15s;}
.stButton button:hover, .stDownloadButton button:hover {transform: translateY(-1px);}
</style>""", unsafe_allow_html=True)
st.title("Dashboard Mekanika Bahan")
st.caption(f"Penampang: **{JENIS[jenis]}** · Standar: SNI 1729 / 2847 / 7973")

with st.container(border=True):
    k0, k1, k2, k3, k4 = st.columns([2, 1, 1, 1.3, 1], vertical_alignment="bottom")
    M_kNm = float(k0.number_input("Momen rencana Mu (kN·m)" if jenis == 5 else "Momen lentur M (kN·m)",
                                  min_value=0.001, step=5.0, key=KM))
    k1.button("Kurangi 10%", on_click=kali_momen, args=(0.9,), width="stretch")
    k2.button("Tambah 10%", on_click=kali_momen, args=(1.1,), width="stretch")
    k3.button("Pakai momen izin", on_click=ke_momen_izin, width="stretch", type="primary")
    k4.button("Atur ulang", on_click=set_momen, args=(DEF_M[jenis],), width="stretch")
with st.expander("Belum tahu nilai momen? Hitung dari beban dan panjang balok"):
    KASUS = {"Dua tumpuan, beban di tengah": ("P (kN)", lambda w, L: w * L / 4),
             "Dua tumpuan, beban merata": ("q (kN/m)", lambda w, L: w * L**2 / 8),
             "Kantilever, beban di ujung": ("P (kN)", lambda w, L: w * L),
             "Kantilever, beban merata": ("q (kN/m)", lambda w, L: w * L**2 / 2)}
    kasus = st.selectbox("Bentuk pembebanan", list(KASUS))
    satuan, rumus = KASUS[kasus]
    h1_, h2_ = st.columns(2)
    beban = h1_.number_input(f"Besar beban {satuan}", min_value=0.0, value=10.0)
    bentang = h2_.number_input("Panjang balok (m)", min_value=0.1, value=4.0)
    m_hit = rumus(beban, bentang)
    st.write(f"Momen maksimum = **{m_hit:,.2f} kN·m** (berat sendiri balok belum termasuk).")
    if jenis == 5:
        st.caption("Untuk beton bertulang, masukkan beban yang sudah dikalikan faktor beban.")
    st.button("Gunakan momen ini", on_click=set_momen, args=(m_hit,), disabled=m_hit <= 0)

with st.expander("Cara pakai"):
    st.markdown("1. Di panel kiri, pilih bentuk penampang, material, dan ukuran (dalam mm).\n"
                "2. Isi momen, atau hitung dari beban di atas.\n"
                "3. Baca kesimpulan AMAN atau TIDAK AMAN.")

data.append(M_kNm)

LABEL = {1: ["b", "h", "M"], 2: ["B", "H", "tf", "tw", "M"], 3: ["bf", "tf", "tw", "hw", "M"],
         4: ["b1", "h1", "E1", "b2", "h2", "E2", "M"],
         5: ["b", "h", "dp", "f'c", "fy", "nt", "dt", "nc", "dc", "Mu"], 6: ["B", "H", "t", "M"]}
TIDAK_DISWEEP = {4: (2, 5), 5: (5, 7)}

pesan = validasi(jenis, data)
if pesan:
    st.error(f"{pesan}")
    st.stop()


# ------------------------------------------------------------------
# ANALISIS (memanggil fungsi perhitungan asli)
# ------------------------------------------------------------------
def analisis(jenis, data, mat):
    hasil = hitung_penampang(jenis, data)
    A, xb, yb, Ix, Iy = hasil[:5]
    segmen = susun_segmen(jenis, data)
    if jenis == 5:
        info = hasil[7]
    elif jenis == 4:
        info = {"mat1": mat[0], "mat2": mat[1]}
    else:
        info = mat
    allow = hitung_allowable_stress(jenis, info)
    status = evaluasi_status_keamanan(jenis, data, hasil, allow, segmen=segmen, yb=yb, Ix=Ix)
    return dict(hasil=hasil, A=A, xb=xb, yb=yb, Ix=Ix, Iy=Iy, segmen=segmen, allow=allow,
                status=status, rc=hasil[7] if jenis == 5 else None)


R = analisis(jenis, data, mat)
S, rc = R["status"], R["rc"]
M = M_kNm * 1e6
H = max(s["y1"] for s in R["segmen"])
yb, Ix = R["yb"], R["Ix"]
M_izin = M_kNm / S["dcr_maks"] if S["dcr_maks"] > 0 else float("inf")
st.session_state[f"{K}_izin"] = M_izin


# ------------------------------------------------------------------
# GEOMETRI GAMBAR PENAMPANG
# ------------------------------------------------------------------
def bentuk(jenis, d):
    W = "#cfd8dc"
    if jenis == 1:
        b, h = d[:2]
        return [(-b / 2, b / 2, 0, h, W, "Penampang")]
    if jenis == 2:
        B, Ht, tf, tw = d[:4]
        return [(-B / 2, B / 2, 0, tf, W, "Sayap bawah"), (-tw / 2, tw / 2, tf, Ht - tf, W, "Badan"),
                (-B / 2, B / 2, Ht - tf, Ht, W, "Sayap atas")]
    if jenis == 3:
        bf, tf, tw, hw = d[:4]
        return [(-tw / 2, tw / 2, 0, hw, W, "Badan"), (-bf / 2, bf / 2, hw, hw + tf, W, "Sayap")]
    if jenis == 4:
        b1, h1, _, b2, h2 = d[:5]
        return [(-b1 / 2, b1 / 2, 0, h1, "#a5d6a7", "Material 1"),
                (-b2 / 2, b2 / 2, h1, h1 + h2, "#90caf9", "Material 2")]
    if jenis == 6:
        B, Ht, t = d[:3]
        return [(-B / 2, B / 2, 0, t, W, "Sayap bawah"), (-B / 2, -B / 2 + t, t, Ht - t, W, "Dinding kiri"),
                (B / 2 - t, B / 2, t, Ht - t, W, "Dinding kanan"), (-B / 2, B / 2, Ht - t, Ht, W, "Sayap atas")]
    return [(-d[0] / 2, d[0] / 2, 0, d[1], "#eeeeee", "Beton")]


def titik_hover(fig, x, y, teks, row, col):
    fig.add_trace(go.Scatter(x=[x], y=[y], mode="markers", marker=dict(opacity=0), hovertext=teks,
                             hoverinfo="text", showlegend=False), row=row, col=col)


def legenda(fig, nama, warna, row, col, dash=None):
    fig.add_trace(go.Scatter(x=[None], y=[None], mode="lines", name=nama,
                             line=dict(color=warna, width=3, dash=dash)), row=row, col=col)


def tegangan_di(y):
    idx = 0
    for i, s in enumerate(R["segmen"]):
        if s["y0"] - 1e-9 <= y <= s["y1"] + 1e-9:
            idx = i
    s = R["segmen"][idx]
    sg = float(sigma_lentur(y, s["faktor"], M, yb, Ix))
    al = R["allow"][f"mat{idx + 1}"] if jenis == 4 else R["allow"]
    return sg, (al["izin_tarik"] if sg >= 0 else al["izin_tekan"])


# ------------------------------------------------------------------
# DIAGRAM 1: PENAMPANG + TEGANGAN LENTUR (jenis 1-4 & 6)
# ------------------------------------------------------------------
def fig_lentur(o, yp):
    rects = bentuk(jenis, data)
    Bmax = max(r[1] - r[0] for r in rects)
    fig = make_subplots(rows=1, cols=2, shared_yaxes=True, column_widths=[0.38, 0.62],
                        horizontal_spacing=0.04,
                        subplot_titles=("Penampang (mm)", f"Distribusi tegangan lentur (M = {M_kNm:g} kN·m)"))
    for x0, x1, y0, y1, w, nm in rects:
        fig.add_shape(type="rect", x0=x0, x1=x1, y0=y0, y1=y1, fillcolor=w,
                      line=dict(color="#333", width=1.2), row=1, col=1)
        titik_hover(fig, (x0 + x1) / 2, (y0 + y1) / 2, f"{nm}<br>{x1 - x0:g} × {y1 - y0:g} mm", 1, 1)

    smax = 1e-9
    for s in R["segmen"]:
        y = np.linspace(s["y0"], s["y1"], 200)
        sg = sigma_lentur(y, s["faktor"], M, yb, Ix)
        for arr, w in ((np.maximum(sg, 0), MERAH), (np.minimum(sg, 0), BIRU)):
            fig.add_trace(go.Scatter(x=arr, y=y, mode="lines", line=dict(width=0), fill="tozerox",
                                     fillcolor=w, hoverinfo="skip", showlegend=False), row=1, col=2)
        fig.add_trace(go.Scatter(x=sg, y=y, mode="lines", line=dict(color="black", width=2.5),
                                 hovertemplate="y = %{y:.1f} mm<br>σ = %{x:.2f} MPa<extra></extra>",
                                 showlegend=False), row=1, col=2)
        smax = max(smax, float(np.abs(sg).max()))
    legenda(fig, "Daerah tarik (+)", "rgba(220,50,50,0.7)", 1, 2)
    legenda(fig, "Daerah tekan (−)", "rgba(50,90,220,0.7)", 1, 2)

    if o["iz"]:
        segs = [(s, R["allow"][f"mat{i + 1}"] if jenis == 4 else R["allow"])
                for i, s in enumerate(R["segmen"])]
        if jenis != 4:
            segs = [({"y0": 0, "y1": H}, R["allow"])]
        for s, al in segs:
            for v, w in ((al["izin_tarik"], "crimson"), (-al["izin_tekan"], "navy")):
                fig.add_shape(type="line", x0=v, x1=v, y0=s["y0"], y1=s["y1"],
                              line=dict(color=w, dash="dashdot", width=1.6), row=1, col=2)
                smax = max(smax, abs(v))
        if jenis == 4:
            legenda(fig, "Batas izin (per material)", "crimson", 1, 2, "dashdot")
        else:
            legenda(fig, f"Izin tarik (+{R['allow']['izin_tarik']:.1f} MPa)", "crimson", 1, 2, "dashdot")
            legenda(fig, f"Izin tekan (−{R['allow']['izin_tekan']:.1f} MPa)", "navy", 1, 2, "dashdot")

    if o["lb"]:
        pts = {}
        for s in R["segmen"]:
            for y in (s["y0"], s["y1"]):
                v = float(sigma_lentur(y, s["faktor"], M, yb, Ix))
                if abs(v) > 1e-9:
                    pts[(round(v, 4), round(y, 3))] = (v, y)
        for v, y in pts.values():
            fig.add_trace(go.Scatter(x=[v], y=[y], mode="markers+text", text=[f"{v:+.2f} MPa"],
                                     textposition="middle right" if v > 0 else "middle left",
                                     marker=dict(size=8, color="darkred" if v > 0 else "darkblue"),
                                     hoverinfo="skip", showlegend=False), row=1, col=2)
    if o["na"]:
        for c in (1, 2):
            ann = dict(annotation_text=f"Garis netral y = {yb:.1f} mm", annotation_position="top right") if c == 2 else {}
            fig.add_hline(y=yb, line=dict(color=HIJAU, dash="dash", width=1.6), row=1, col=c, **ann)
    if yp is not None:
        sg, _ = tegangan_di(yp)
        for c in (1, 2):
            fig.add_hline(y=yp, line=dict(color="orange", dash="dot", width=2), row=1, col=c)
        fig.add_trace(go.Scatter(x=[sg], y=[yp], mode="markers+text", text=[f"σ = {sg:+.2f}"],
                                 textposition="top center", marker=dict(size=12, color="orange",
                                 line=dict(color="black", width=1)), name="Titik tinjau"), row=1, col=2)

    fig.update_xaxes(range=[-Bmax * 0.7, Bmax * 0.7], row=1, col=1, title="Lebar (mm)",
                     tickmode="array", tickvals=[-Bmax / 2, 0, Bmax / 2],
                     ticktext=[f"{-Bmax / 2:g}", "0", f"{Bmax / 2:g}"])
    fig.update_xaxes(range=[-1.6 * smax, 1.6 * smax], row=1, col=2, zeroline=True,
                     zerolinewidth=1.5, zerolinecolor="black", title="σ lentur (MPa)  [+ tarik, − tekan]")
    fig.update_yaxes(range=[-0.05 * H, 1.1 * H], title="y dari sisi bawah (mm)", row=1, col=1)
    fig.update_layout(height=600, template="plotly_white", margin=dict(t=60, b=10),
                      legend=dict(orientation="h", y=-0.12))
    return fig


# ------------------------------------------------------------------
# DIAGRAM 2: BETON BERTULANG (penampang, regangan, blok Whitney)
# ------------------------------------------------------------------
def fig_rc(o, yp):
    b, h, dp, c, a = rc["b"], rc["h"], rc["dp"], rc["c"], rc["a"]
    ybn, y_bl = rc["yb"], rc["y_blok_bawah"]
    fig = make_subplots(rows=1, cols=3, shared_yaxes=True, column_widths=[0.28, 0.34, 0.38],
                        horizontal_spacing=0.03,
                        subplot_titles=("Penampang (mm)", "Regangan ultimit", "Blok tegangan Whitney (MPa)"))
    for y0, y1, w, nm in ((0, ybn, "#ffe3e3", "Zona tarik (retak)"), (ybn, h, "#e3f2fd", f"Zona tekan (c = {c:.1f} mm)"),
                          (y_bl, h, "rgba(33,113,181,0.6)", f"Blok tekan Whitney (a = {a:.1f} mm)")):
        fig.add_shape(type="rect", x0=-b / 2, x1=b / 2, y0=y0, y1=y1, fillcolor=w, layer="below",
                      line=dict(color="#333", width=1), row=1, col=1)
        titik_hover(fig, b * 0.35, (y0 + y1) / 2, nm, 1, 1)
    if o["sk"]:  # sengkang (ilustrasi): mengelilingi tulangan terluar
        ins = dp - max(data[6], data[8] if data[7] > 0 else 0) / 2
        fig.add_shape(type="rect", x0=-b / 2 + ins, x1=b / 2 - ins, y0=ins, y1=h - ins, layer="below",
                      line=dict(color="#6d4c41", width=2.5, dash="dot"), row=1, col=1)
        legenda(fig, "Sengkang (ilustrasi)", "#6d4c41", 1, 1, "dot")
    for n, dia, y, nm, w in ((data[5], data[6], dp, "Tulangan tarik", "#c62828"),
                             (data[7], data[8], h - dp, "Tulangan tekan", "#1565c0")):
        if n > 0:
            xs = posisi_tulangan(n, b, dp)
            for x in xs:  # lingkaran digambar sesuai diameter sebenarnya (mm)
                fig.add_shape(type="circle", x0=x - dia / 2, x1=x + dia / 2, y0=y - dia / 2, y1=y + dia / 2,
                              fillcolor=w, line=dict(color="black", width=1), row=1, col=1)
            fig.add_trace(go.Scatter(x=xs, y=[y] * len(xs), mode="markers", marker=dict(size=14, opacity=0),
                                     hovertemplate=f"{nm} D{dia:g}<br>y = {y:.1f} mm<extra></extra>",
                                     showlegend=False), row=1, col=1)
            fig.add_trace(go.Scatter(x=[None], y=[None], mode="markers", name=f"{nm} ({n} D{dia:g})",
                                     marker=dict(size=11, color=w, line=dict(color="black", width=1))), row=1, col=1)

    et_top, e_bot = -rc["ecu"], rc["ecu"] * ybn / c
    fig.add_trace(go.Scatter(x=[0, et_top, 0], y=[ybn, h, h], fill="toself", fillcolor=BIRU, mode="lines",
                             line=dict(width=0), hoverinfo="skip", showlegend=False), row=1, col=2)
    fig.add_trace(go.Scatter(x=[0, e_bot, 0], y=[ybn, 0, 0], fill="toself", fillcolor=MERAH, mode="lines",
                             line=dict(width=0), hoverinfo="skip", showlegend=False), row=1, col=2)
    fig.add_trace(go.Scatter(x=[et_top, 0, e_bot], y=[h, ybn, 0], mode="lines", line=dict(color="black", width=2.5),
                             hovertemplate="y = %{y:.1f} mm<br>ε = %{x:.5f}<extra></extra>", showlegend=False),
                  row=1, col=2)
    pts = [(et_top, h, f"εcu = −{rc['ecu']:.3f}", "middle left"),
           (rc["et"], dp, f"εt = +{rc['et']:.5f}", "middle right")]
    if rc["Asc"] > 0:
        pts.append((-rc["esc"], h - dp, f"εs' = {-rc['esc']:+.5f}", "middle left"))
    if o["lb"]:
        for x, y, t, pos in pts:
            fig.add_trace(go.Scatter(x=[x], y=[y], mode="markers+text", text=[t], textposition=pos,
                                     marker=dict(size=9, color="darkred" if x > 0 else "darkblue"),
                                     hoverinfo="skip", showlegend=False), row=1, col=2)
    emax = max(abs(et_top), abs(e_bot), abs(rc["et"]), rc["ey"]) * 1.9
    if o["iz"]:
        for v in (rc["ey"], -rc["ey"]):
            fig.add_vline(x=v, line=dict(color="crimson", dash="dashdot", width=1.4), row=1, col=2)
        legenda(fig, f"Regangan leleh ±εy ({rc['ey']:.5f})", "crimson", 1, 2, "dashdot")

    fcb = -0.85 * rc["fc"]
    fig.add_trace(go.Scatter(x=[0, fcb, fcb, 0], y=[y_bl, y_bl, h, h], fill="toself", fillcolor=BIRU,
                             line=dict(color="black", width=2), hovertemplate="0.85 f'c = %{x:.2f} MPa<extra></extra>",
                             showlegend=False), row=1, col=3)
    fig.add_trace(go.Scatter(x=[0, rc["fs"]], y=[dp, dp], mode="lines+markers", line=dict(color="#c62828", width=6),
                             name=f"fs = {rc['fs']:+.1f} MPa (Ts = {rc['Ts'] / 1e3:.1f} kN)"), row=1, col=3)
    smx = max(abs(fcb), abs(rc["fs"]))
    if rc["Asc"] > 0:
        fig.add_trace(go.Scatter(x=[0, -rc["fsc"]], y=[h - dp] * 2, mode="lines+markers",
                                 line=dict(color="#1565c0", width=6),
                                 name=f"fs' = {-rc['fsc']:+.1f} MPa (Cs = {rc['Cs'] / 1e3:.1f} kN)"), row=1, col=3)
        smx = max(smx, abs(rc["fsc"]))
    if o["lb"]:
        fig.add_annotation(x=fcb, y=h - a / 2, text=f"Cc = {rc['Cc'] / 1e3:.1f} kN<br>0.85f'c = {fcb:.2f}",
                           showarrow=False, xanchor="left", xshift=6, row=1, col=3, bgcolor="white")
    if o["na"]:
        for cc in (1, 2, 3):
            ann = dict(annotation_text=f"Garis netral (c = {c:.1f} mm)", annotation_position="bottom right") if cc == 3 else {}
            fig.add_hline(y=ybn, line=dict(color=HIJAU, dash="dash", width=1.6), row=1, col=cc, **ann)
    if yp is not None:
        for cc in (1, 2, 3):
            fig.add_hline(y=yp, line=dict(color="orange", dash="dot", width=2), row=1, col=cc)
    fig.update_xaxes(range=[-b * 0.7, b * 0.7], scaleanchor="y", scaleratio=1, row=1, col=1,
                     tickmode="array", tickvals=[-b / 2, 0, b / 2],
                     ticktext=[f"{-b / 2:g}", "0", f"{b / 2:g}"])
    fig.update_xaxes(range=[-emax, emax], zeroline=True, zerolinecolor="black", title="ε [+ tarik, − tekan]", row=1, col=2)
    fig.update_xaxes(range=[-1.7 * smx, 1.7 * smx], zeroline=True, zerolinecolor="black", title="σ (MPa)", row=1, col=3)
    fig.update_yaxes(range=[-0.05 * h, 1.1 * h], title="y dari sisi bawah (mm)", row=1, col=1)
    fig.update_layout(height=620, template="plotly_white", margin=dict(t=60, b=10),
                      legend=dict(orientation="h", y=-0.14))
    return fig


# ------------------------------------------------------------------
# INTERAKTIVITAS DIAGRAM
# ------------------------------------------------------------------
KONFIG = {"scrollZoom": False, "doubleClick": False, "displaylogo": False,
          "toImageButtonOptions": {"filename": "diagram_tegangan", "scale": 3},
          "modeBarButtonsToRemove": ["zoom2d", "pan2d", "zoomIn2d", "zoomOut2d",
                                     "autoScale2d", "resetScale2d", "select2d", "lasso2d"]}


def kunci(fig):
    """Sumbu dikunci: diagram tidak bisa di-zoom atau digeser."""
    fig.update_layout(dragmode=False, hoverlabel=dict(font_size=14))
    fig.update_xaxes(fixedrange=True)
    fig.update_yaxes(fixedrange=True)


def animasikan(fig):
    """Animasi beban 0-150% M. Valid untuk elastis linier: tegangan sebanding dengan M."""
    idx = [i for i, t in enumerate(fig.data)
           if t.xaxis == "x2" and t.x is not None and any(v is not None for v in t.x)]
    faktor = [k / 10 for k in range(16)]
    frames = []
    for f in faktor:
        isi = []
        for i in idx:
            t = fig.data[i]
            x = np.asarray(t.x, dtype=float) * f
            tr = go.Scatter(x=x)
            if t.mode and "text" in t.mode:
                tr.text = [f"{v:+.2f} MPa" for v in x]
            isi.append(tr)
        frames.append(go.Frame(name=f"{f:.1f}", data=isi, traces=idx))
    fig.frames = frames
    gerak = dict(frame=dict(duration=120, redraw=False), transition=dict(duration=100))
    fig.update_layout(
        height=700, margin=dict(t=120, b=110), legend=dict(y=1.08, yanchor="bottom"),
        updatemenus=[dict(type="buttons", x=0, y=-0.14, xanchor="left", yanchor="top",
                          showactive=False,
                          buttons=[dict(label="Animasi beban", method="animate",
                                        args=[None, dict(gerak, mode="immediate")])])],
        sliders=[dict(active=10, x=0.22, len=0.78, y=-0.11,
                      currentvalue=dict(prefix="Beban: "),
                      steps=[dict(label=f"{f * M_kNm:.3g}", method="animate",
                                  args=[[f"{f:.1f}"], dict(gerak, mode="immediate")])
                             for f in faktor])])


# ------------------------------------------------------------------
# TAMPILAN UTAMA
# ------------------------------------------------------------------
if S["aman"]:
    st.success(f"**AMAN terhadap lentur.** Terpakai {S['dcr_maks']:.0%} dari batas. "
               f"Momen terbesar yang diizinkan sekitar {M_izin:,.2f} kN·m.")
elif S["dcr_maks"] > 1:
    st.error(f"**TIDAK AMAN.** Terpakai {S['dcr_maks']:.0%} dari batas. Coba tambah tinggi penampang, "
             "pilih material yang lebih kuat, atau kurangi beban.")
else:
    st.error("**TIDAK AMAN.** Ada syarat yang belum terpenuhi. Lihat tab Status keamanan.")
st.caption("Pemeriksaan ini hanya untuk lentur, belum mencakup geser dan lendutan.")

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Rasio pakai (DCR)", f"{S['dcr_maks']:.3f}", border=True,
          delta=f"{(1 - S['dcr_maks']) * 100:+.0f}% sisa kapasitas",
          delta_color="normal" if S["dcr_maks"] <= 1 else "inverse",
          help="Rasio tegangan atau kapasitas. Harus ≤ 1.")
c2.metric("Faktor keamanan", "∞" if np.isinf(S["safety_factor"]) else f"{S['safety_factor']:.2f}", border=True)
c3.metric("Momen izin (kN·m)", f"{M_izin:,.2f}", border=True, help="Momen terbesar yang masih diizinkan.")
c4.metric("Luas A (mm²)", f"{R['A']:,.0f}", border=True, help="Luas potongan balok.")
c5.metric("Ix (×10⁶ mm⁴)", f"{Ix / 1e6:,.2f}", border=True, help="Momen inersia: makin besar, makin kaku.")
st.progress(min(float(S["dcr_maks"]), 1.0), text=f"Kapasitas terpakai {S['dcr_maks']:.0%}")

tab1, tab2, tab3, tab4 = st.tabs(["Diagram", "Status keamanan", "Sensitivitas", "Ringkasan & unduh"])

# ---------------------------- TAB 1 -------------------------------
with tab1:
    with st.expander("Opsi tampilan & titik tinjau", expanded=False):
        a1, a2, a3, a4, a5 = st.columns(5)
        o = dict(na=a1.toggle("Garis netral", True),
                 iz=a2.toggle("Batas leleh εy" if jenis == 5 else "Batas tegangan izin", True),
                 lb=a3.toggle("Label nilai", True),
                 sk=a4.toggle("Sengkang (ilustrasi)", True) if jenis == 5 else False)
        yp = None
        if a5.toggle("Titik tinjau (serat)", False):
            KY = f"{K}_yp"
            st.session_state[KY] = min(st.session_state.get(KY, float(H) / 2), float(H))

            def set_y(v):
                st.session_state[KY] = float(v)

            t0, t1, t2, t3 = st.columns([2, 1, 1, 1], vertical_alignment="bottom")
            yp = t0.number_input("Posisi y dari sisi bawah (mm)", min_value=0.0, max_value=float(H),
                                 step=float(H) / 20, key=KY)
            t1.button("Serat bawah", on_click=set_y, args=(0.0,), width="stretch")
            t2.button("Garis netral", on_click=set_y, args=(yb,), width="stretch")
            t3.button("Serat atas", on_click=set_y, args=(H,), width="stretch")
    fig_utama = fig_rc(o, yp) if jenis == 5 else fig_lentur(o, yp)
    kunci(fig_utama)
    if jenis != 5:
        animasikan(fig_utama)
    tampil(fig_utama, config=KONFIG)
    st.caption("Klik nama pada legenda untuk menyembunyikan atau menampilkan garis.")
    if yp is not None:
        if jenis == 5:
            eps = -rc["ecu"] * (yp - rc["yb"]) / rc["c"]
            zona = "blok tekan Whitney" if yp >= rc["y_blok_bawah"] else ("zona tekan" if yp > rc["yb"] else "zona tarik")
            st.info(f"y = {yp:.1f} mm → regangan ε = **{eps:+.5f}** ({zona})")
        else:
            sg, izin = tegangan_di(yp)
            ok = abs(sg) <= izin + 1e-9
            st.info(f"y = {yp:.1f} mm → σ = **{sg:+.2f} MPa** ({'tarik' if sg >= 0 else 'tekan'}), "
                    f"izin = {izin:.2f} MPa, DCR = {abs(sg) / izin:.2f} → {'OK' if ok else 'GAGAL'}")

# ---------------------------- TAB 2 -------------------------------
with tab2:
    st.subheader(f"Pemeriksaan [{R['allow']['metode']}]")
    df = pd.DataFrame([{"Komponen": it["komponen"], "Aktual": it["aktual"], "Izin / Batas": it["izin"],
                        "Satuan": it["satuan"], "DCR": min(it["dcr"], 99.0), "SF": min(it["sf"], 99.0),
                        "Status": "OK" if it["aman"] else "GAGAL"} for it in S["detail"]])
    st.dataframe(df, hide_index=True,
                 column_config={"DCR": st.column_config.ProgressColumn("DCR", min_value=0.0, max_value=1.5, format="%.2f")})
    fb = go.Figure(go.Bar(x=df["DCR"], y=df["Komponen"], orientation="h",
                          marker_color=["#2e7d32" if it["aman"] else "#c62828" for it in S["detail"]],
                          text=[f"{v:.2f}" for v in df["DCR"]], textposition="outside",
                          hovertemplate="%{y}<br>DCR = %{x:.3f}<extra></extra>"))
    fb.add_vline(x=1.0, line=dict(color="black", dash="dash"), annotation_text="Batas DCR = 1")
    fb.update_layout(height=120 + 60 * len(df), template="plotly_white", xaxis_title="DCR (rasio tegangan / kapasitas)",
                     yaxis=dict(autorange="reversed"), margin=dict(t=30))
    tampil(fb)

    al = R["allow"]
    if jenis in (1, 2, 3, 6):
        st.write(f"**Material:** {al['nama_material']} — izin tarik **+{al['izin_tarik']:.2f} MPa**, "
                 f"izin tekan **−{al['izin_tekan']:.2f} MPa** ({al['keterangan']})")
    elif jenis == 4:
        for k in ("mat1", "mat2"):
            st.write(f"**{al[k]['nama']}** — +{al[k]['izin_tarik']:.2f} / −{al[k]['izin_tekan']:.2f} MPa")
    else:
        st.write(f"Batas tekan beton 0.85f'c = **{al['izin_tekan_beton']:.2f} MPa**, leleh baja fy = **{al['izin_tarik_baja']:.0f} MPa**, "
                 f"φMn = **{al['kapasitas_desain_phiMn']:.2f} kN·m** vs Mu = **{al['momen_rencana_Mu']:.2f} kN·m**")
        for jml, dia, nm in ((data[5], data[6], "tarik"), (data[7], data[8], "tekan")):
            if jml > 1:
                jarak = (data[0] - 2 * data[2]) / (jml - 1) - dia
                if jarak < max(25.0, dia):
                    st.warning(f"Jarak bersih tulangan {nm} = {jarak:.1f} mm < {max(25.0, dia):g} mm")

    with st.expander("Verifikasi keseimbangan gaya & momen"):
        baja = susun_baja(jenis, data)
        N_tot, M_tot, gaya = verifikasi(R["segmen"], M, yb, Ix, baja, rc=rc)
        st.write(f"Gaya normal total (harus 0): `{N_tot:.3e} N` → {'OK' if abs(N_tot) <= 1e-4 * gaya else 'TIDAK SEIMBANG'}")
        if jenis == 5:
            st.write(f"Mn = `{M_tot / 1e6:.3f} kN·m`, φMn = `{rc['phi_Mn'] / 1e6:.3f} kN·m`")
        else:
            st.write(f"Momen dari tegangan = `{M_tot / 1e6:.4f} kN·m` (input {M_kNm:.4f}) → "
                     f"{'OK' if math.isclose(M_tot, M, rel_tol=1e-4) else 'TIDAK SESUAI'}")

# ---------------------------- TAB 3 -------------------------------
with tab3:
    st.subheader("1) Kapasitas terhadap momen")
    Mx = np.linspace(0, max(2 * M_izin, 1.3 * M_kNm), 80)
    fm = go.Figure()
    fm.add_trace(go.Scatter(x=Mx, y=Mx / M_izin, mode="lines", line=dict(color="#1565c0", width=3), name="DCR",
                            hovertemplate="M = %{x:.1f} kN·m<br>DCR = %{y:.3f}<extra></extra>"))
    fm.add_hrect(y0=1, y1=max(2.5, 1.3 * M_kNm / M_izin), fillcolor="rgba(220,50,50,0.12)", line_width=0)
    fm.add_hline(y=1, line=dict(color="black", dash="dash"))
    fm.add_trace(go.Scatter(x=[M_kNm], y=[S["dcr_maks"]], mode="markers+text", text=["Beban saat ini"],
                            textposition="top left", marker=dict(size=13, color="orange", line=dict(color="black", width=1)),
                            showlegend=False))
    fm.update_layout(height=380, template="plotly_white", xaxis_title="Momen M (kN·m)", yaxis_title="DCR",
                     margin=dict(t=20))
    tampil(fm)
    st.caption(f"Momen maksimum yang masih diizinkan ≈ **{M_izin:,.2f} kN·m** (DCR = 1).")

    st.subheader("2) Variasi parameter geometri / mutu")
    idxs = [i for i in range(len(data) - 1) if i not in TIDAK_DISWEEP.get(jenis, ())]
    p1, p2 = st.columns([1, 2])
    ip = p1.selectbox("Parameter yang divariasikan", idxs, format_func=lambda i: f"{LABEL[jenis][i]}  (saat ini {data[i]:g})")
    q1, q2 = p2.columns(2)
    lo = q1.number_input("Dari (% nilai saat ini)", 1, 1000, 50, 10)
    hi = q2.number_input("Sampai (% nilai saat ini)", 1, 1000, 150, 10)
    lo, hi = sorted((lo, hi))
    vals = np.linspace(data[ip] * lo / 100, data[ip] * hi / 100, 41)
    rows = []
    for v in vals:
        d = list(data)
        d[ip] = float(v)
        try:
            if validasi(jenis, d):
                raise ValueError
            r = analisis(jenis, d, mat)
            rows.append((v, r["status"]["dcr_maks"], r["status"]["aman"]))
        except Exception:
            rows.append((v, np.nan, False))
    sw = pd.DataFrame(rows, columns=["v", "dcr", "aman"])
    fs = go.Figure()
    fs.add_trace(go.Scatter(x=sw["v"], y=sw["dcr"], mode="lines+markers", line=dict(color="#555"),
                            marker=dict(size=7, color=["#2e7d32" if a else "#c62828" for a in sw["aman"]]),
                            hovertemplate=f"{LABEL[jenis][ip]} = %{{x:.2f}}<br>DCR = %{{y:.3f}}<extra></extra>", name="DCR"))
    fs.add_hline(y=1, line=dict(color="black", dash="dash"), annotation_text="DCR = 1")
    fs.add_trace(go.Scatter(x=[data[ip]], y=[S["dcr_maks"]], mode="markers", name="Saat ini",
                            marker=dict(size=14, symbol="diamond", color="orange", line=dict(color="black", width=1))))
    fs.update_layout(height=400, template="plotly_white", xaxis_title=LABEL[jenis][ip], yaxis_title="DCR maks",
                     margin=dict(t=20), legend=dict(orientation="h", y=-0.2))
    tampil(fs)
    aman_v = sw.loc[sw["aman"], "v"]
    if len(aman_v):
        st.caption(f"Nilai {LABEL[jenis][ip]} yang memenuhi syarat dalam rentang ini: "
                   f"**{aman_v.min():.2f} – {aman_v.max():.2f}**")
    else:
        st.caption("Tidak ada nilai dalam rentang ini yang memenuhi syarat — perlebar rentang.")

# ---------------------------- TAB 4 -------------------------------
with tab4:
    ring = {"Luas penampang A (mm²)": R["A"], "Titik berat xb (mm)": R["xb"], "Garis netral yb dari bawah (mm)": yb,
            "Momen inersia Ix (mm⁴)": Ix, "Momen inersia Iy (mm⁴)": R["Iy"]}
    if jenis == 4:
        ring["Rasio modular n = E2/E1"] = R["hasil"][5]
    if jenis == 5:
        ring.update({"β1": rc["beta1"], "Tinggi efektif d (mm)": rc["d"], "As tarik (mm²)": rc["As"],
                     "As' tekan (mm²)": rc["Asc"], "Garis netral c (mm)": rc["c"], "Tinggi blok tekan a (mm)": rc["a"],
                     "Regangan tarik εt": rc["et"], "Kategori penampang": rc["kategori_regangan"], "φ": rc["phi"],
                     "Cc (kN)": rc["Cc"] / 1e3, "Cs (kN)": rc["Cs"] / 1e3, "Ts (kN)": rc["Ts"] / 1e3,
                     "Mn (kN·m)": rc["Mn"] / 1e6, "φMn (kN·m)": rc["phi_Mn"] / 1e6, "Mu (kN·m)": rc["Mu"] / 1e6})
    else:
        ring["Tegangan serat bawah (MPa)"] = float(sigma_lentur(0, R["segmen"][0]["faktor"], M, yb, Ix))
        ring["Tegangan serat atas (MPa)"] = float(sigma_lentur(H, R["segmen"][-1]["faktor"], M, yb, Ix))
    ring.update({"DCR maks": S["dcr_maks"], "Faktor keamanan": S["safety_factor"], "Status": S["status"]})
    dfr = pd.DataFrame({"Parameter": list(ring), "Nilai": [str(v) if isinstance(v, str) else f"{v:,.4f}" for v in ring.values()]})
    st.dataframe(dfr, hide_index=True)
    d1, d2 = st.columns(2)
    d1.download_button("Unduh ringkasan (CSV)", dfr.to_csv(index=False).encode("utf-8"),
                       file_name="ringkasan_mekanika_bahan.csv", mime="text/csv")
    d2.download_button("Unduh diagram interaktif (HTML)", fig_utama.to_html(include_plotlyjs="cdn").encode("utf-8"),
                       file_name="diagram_tegangan.html", mime="text/html")
