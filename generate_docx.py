import os
import sys
import zipfile
from xml.sax.saxutils import escape
import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from motion_pipeline import MotionPipeline

def create_browser_mockup(hud_frame, url_text, title_text, mode_badge):
    """Wraps the HUD frame in a clean web-app browser mockup similar to referensi.pdf."""
    h, w = hud_frame.shape[:2]
    canvas_w = w + 80
    canvas_h = h + 150
    canvas = np.full((canvas_h, canvas_w, 3), 242, dtype=np.uint8)

    # Top browser address bar (dark gray)
    cv2.rectangle(canvas, (0, 0), (canvas_w, 38), (55, 55, 58), -1)
    cv2.circle(canvas, (18, 19), 6, (90, 90, 95), -1)
    cv2.putText(canvas, url_text, (34, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (215, 215, 215), 1, cv2.LINE_AA)

    # Web page title & controls bar
    cv2.putText(canvas, title_text, (canvas_w // 2 - 195, 72),
                cv2.FONT_HERSHEY_DUPLEX, 0.75, (35, 35, 35), 2, cv2.LINE_AA)

    # Subtitle / prediction status badge
    cv2.putText(canvas, mode_badge, (canvas_w // 2 - 175, 102),
                cv2.FONT_HERSHEY_SIMPLEX, 0.58, (20, 90, 40), 2, cv2.LINE_AA)

    # Place HUD frame centered
    y0 = 120
    x0 = 40
    canvas[y0:y0+h, x0:x0+w] = hud_frame
    cv2.rectangle(canvas, (x0-1, y0-1), (x0+w+1, y0+h+1), (180, 180, 180), 1)
    return canvas

def generate_prototype_images(base_dir):
    data_dir = os.path.join(base_dir, "data")
    out1 = os.path.join(base_dir, "results", "prototipe_gambar1.png")
    out2 = os.path.join(base_dir, "results", "prototipe_gambar2.png")
    os.makedirs(os.path.join(base_dir, "results"), exist_ok=True)

    # Gambar 1: Sparse Lucas-Kanade on traffic_baseline.mp4
    v1 = os.path.join(data_dir, "traffic_baseline.mp4")
    cap1 = cv2.VideoCapture(v1)
    pipe1 = MotionPipeline(method="sparse", use_mog2=True, fps=30.0, mode="traffic")
    pipe1.tripwire_y = 360
    vis1 = None
    for i in range(42):
        ret, frame = cap1.read()
        if not ret:
            break
        res = pipe1.process_frame(frame)
        vis1 = res["vis_frame"]
    cap1.release()
    if vis1 is not None:
        mock1 = create_browser_mockup(
            vis1,
            "127.0.0.1:5000/video_feed?mode=sparse_lk",
            "Motion Tracker & Speed Estimator AI",
            "Mode: Sparse Lucas-Kanade | Est. Speed: ~50-61 km/h"
        )
        cv2.imwrite(out1, mock1)

    # Gambar 2: Dense Gunnar Farneback on traffic_multi_object.mp4
    v2 = os.path.join(data_dir, "traffic_multi_object.mp4")
    cap2 = cv2.VideoCapture(v2)
    pipe2 = MotionPipeline(method="dense", use_mog2=True, fps=30.0, mode="traffic")
    pipe2.tripwire_y = 360
    vis2 = None
    for i in range(48):
        ret, frame = cap2.read()
        if not ret:
            break
        res = pipe2.process_frame(frame)
        vis2 = res["vis_frame"]
    cap2.release()
    if vis2 is not None:
        mock2 = create_browser_mockup(
            vis2,
            "127.0.0.1:5000/video_feed?mode=dense_farneback",
            "Motion Tracker & Speed Estimator AI",
            "Mode: Dense Gunnar Farneback | Multi-Vehicle Tracking"
        )
        cv2.imwrite(out2, mock2)

    return out1, out2

def p_xml(text="", align="both", bold=False, italic=False, sz=24,
          space_before=0, space_after=160, line_spacing=360,
          left_indent=0, first_line=0, hanging=0, page_break_before=False):
    """Generates a WordprocessingML paragraph (<w:p>). sz is in half-points (24 = 12pt)."""
    pPr = []
    if page_break_before:
        pPr.append('<w:pageBreakBefore/>')
    pPr.append(f'<w:spacing w:before="{space_before}" w:after="{space_after}" w:line="{line_spacing}" w:lineRule="auto"/>')
    if left_indent or first_line or hanging:
        ind_attrs = f'w:left="{left_indent}"'
        if hanging:
            ind_attrs += f' w:hanging="{hanging}"'
        elif first_line:
            ind_attrs += f' w:firstLine="{first_line}"'
        pPr.append(f'<w:ind {ind_attrs}/>')
    pPr.append(f'<w:jc w:val="{align}"/>')

    rPr = [
        '<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>',
        f'<w:sz w:val="{sz}"/>',
        f'<w:szCs w:val="{sz}"/>'
    ]
    if bold:
        rPr.append('<w:b/>')
    if italic:
        rPr.append('<w:i/>')

    pPr_str = "".join(pPr)
    rPr_str = "".join(rPr)
    if not text:
        return f'<w:p><w:pPr>{pPr_str}</w:pPr></w:p>'

    escaped = escape(text)
    return f'<w:p><w:pPr>{pPr_str}</w:pPr><w:r><w:rPr>{rPr_str}</w:rPr><w:t xml:space="preserve">{escaped}</w:t></w:r></w:p>'

def p_runs_xml(runs, align="both", space_before=0, space_after=160, line_spacing=360,
               left_indent=0, first_line=0, hanging=0):
    """Paragraph with mixed bold/italic/regular runs. Each run in runs is (text, bold, italic, sz)."""
    pPr = [f'<w:spacing w:before="{space_before}" w:after="{space_after}" w:line="{line_spacing}" w:lineRule="auto"/>']
    if left_indent or first_line or hanging:
        ind_attrs = f'w:left="{left_indent}"'
        if hanging:
            ind_attrs += f' w:hanging="{hanging}"'
        elif first_line:
            ind_attrs += f' w:firstLine="{first_line}"'
        pPr.append(f'<w:ind {ind_attrs}/>')
    pPr.append(f'<w:jc w:val="{align}"/>')

    runs_xml = []
    for item in runs:
        t = item[0]
        b = item[1] if len(item) > 1 else False
        it = item[2] if len(item) > 2 else False
        sz = item[3] if len(item) > 3 else 24
        rPr = [
            '<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>',
            f'<w:sz w:val="{sz}"/>',
            f'<w:szCs w:val="{sz}"/>'
        ]
        if b:
            rPr.append('<w:b/>')
        if it:
            rPr.append('<w:i/>')
        runs_xml.append(f'<w:r><w:rPr>{"".join(rPr)}</w:rPr><w:t xml:space="preserve">{escape(t)}</w:t></w:r>')

    return f'<w:p><w:pPr>{"".join(pPr)}</w:pPr>{"".join(runs_xml)}</w:p>'

def img_xml(rel_id, doc_pr_id, name, cx_emu=5000000, cy_emu=3980000, left_indent=720):
    """Generates a paragraph containing an inline DrawingML image."""
    return f'''<w:p>
  <w:pPr>
    <w:spacing w:before="120" w:after="200" w:line="240" w:lineRule="auto"/>
    <w:ind w:left="{left_indent}"/>
    <w:jc w:val="left"/>
  </w:pPr>
  <w:r>
    <w:drawing>
      <wp:inline distT="0" distB="0" distL="0" distR="0"
                 xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing">
        <wp:extent cx="{cx_emu}" cy="{cy_emu}"/>
        <wp:docPr id="{doc_pr_id}" name="{name}"/>
        <a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">
          <a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">
            <pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">
              <pic:nvPicPr>
                <pic:cNvPr id="{doc_pr_id}" name="{name}"/>
                <pic:cNvPicPr/>
              </pic:nvPicPr>
              <pic:blipFill>
                <a:blip r:embed="{rel_id}" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"/>
                <a:stretch><a:fillRect/></a:stretch>
              </pic:blipFill>
              <pic:spPr>
                <a:xfrm>
                  <a:off x="0" y="0"/>
                  <a:ext cx="{cx_emu}" cy="{cy_emu}"/>
                </a:xfrm>
                <a:prstGeom prst="rect"><a:avLst/></a:prstGeom>
              </pic:spPr>
            </pic:pic>
          </a:graphicData>
        </a:graphic>
      </wp:inline>
    </w:drawing>
  </w:r>
</w:p>'''

def build_docx(output_path, img1_path, img2_path):
    paras = []

    # ==================== COVER PAGE ====================
    paras.append(p_runs_xml([("PROPOSAL ", True, False, 28), ("ASSURANCE OF LEARNING", True, True, 28)],
                            align="center", space_before=240, space_after=120, line_spacing=360))
    paras.append(p_xml("ARTIFICIAL INTELLIGENCE", align="center", bold=True, sz=28, space_before=0, space_after=480))

    paras.append(p_xml("Pengembangan Website Berbasis Optical Flow dan Planar", align="center", bold=True, sz=28, space_after=120))
    paras.append(p_xml("Homography untuk Pelacakan Gerak, Penghitungan", align="center", bold=True, sz=28, space_after=120))
    paras.append(p_xml("Kendaraan, dan Estimasi Kecepatan Real-Time", align="center", bold=True, sz=28, space_after=480))

    paras.append(p_xml("LO:", align="center", bold=True, sz=24, space_after=120))
    paras.append(p_xml("LO 5 - Apply various learning algorithms to solve the problems", align="center", bold=False, sz=24, space_after=100))
    paras.append(p_xml("LO 6 - Analyze the role of Ethical in Artificial Intelligence", align="center", bold=False, sz=24, space_after=480))

    paras.append(p_xml("Disusun Oleh:", align="center", bold=True, sz=24, space_after=200))
    paras.append(p_xml("[Nama Anggota 1] [NIM 1]", align="center", bold=False, sz=24, space_after=100))
    paras.append(p_xml("[Nama Anggota 2] [NIM 2]", align="center", bold=False, sz=24, space_after=100))
    paras.append(p_xml("[Nama Anggota 3] [NIM 3]", align="center", bold=False, sz=24, space_after=480))

    paras.append(p_xml("Kelas:", align="center", bold=True, sz=24, space_after=100))
    paras.append(p_xml("LA08", align="center", bold=False, sz=24, space_after=420))

    paras.append(p_xml("Dosen:", align="center", bold=True, sz=24, space_after=100))
    paras.append(p_xml("Puti Andam Suri, S.Kom., M.TI.", align="center", bold=False, sz=24, space_after=560))

    paras.append(p_xml("BINA NUSANTARA UNIVERSITY", align="center", bold=True, sz=22, space_after=120))
    paras.append(p_xml("Odd Semester - Academic Year 2025/2026", align="center", bold=True, sz=22, space_after=240))
    paras.append(p_xml("Jl. Raya Kb. Jeruk No.27, RT.1/RW.9, Kemanggisan, Kec. Palmerah, Kota Jakarta Barat, Daerah Khusus Ibukota", align="center", bold=False, sz=16, space_after=60, line_spacing=240))
    paras.append(p_xml("Jakarta 11530", align="center", bold=False, sz=16, space_after=0, line_spacing=240))

    # ==================== BAB 1. PENDAHULUAN ====================
    paras.append(p_xml("BAB 1. PENDAHULUAN", align="center", bold=True, sz=24, space_before=120, space_after=360, page_break_before=True))

    paras.append(p_xml("1.1 Latar Belakang", align="left", bold=True, sz=24, space_before=120, space_after=200))
    paras.append(p_xml(
        "Pertumbuhan jumlah kendaraan bermotor di Indonesia terus mengalami peningkatan yang signifikan setiap tahunnya, khususnya pada ruas jalan perkotaan yang membutuhkan pengawasan arus lalu lintas dan kecepatan kendaraan secara berkelanjutan. Berdasarkan data Badan Pusat Statistik (BPS, 2024), jumlah kendaraan bermotor di Indonesia telah melampaui 150 juta unit, namun sistem pemantauan kecepatan dan penghitungan volume kendaraan di sebagian besar ruas jalan masih terbatas. Jumlah kendaraan yang harus dipantau sangatlah besar, sehingga jika tidak didukung oleh sistem pemantauan otomatis yang mampu menganalisis pergerakan dan laju kendaraan secara cepat, maka pengelolaan lalu lintas serta pencegahan pelanggaran batas kecepatan akan semakin terhambat. Semakin padat arus kendaraan yang melintas berarti semakin tinggi pula risiko kelalaian dan kesalahan pengukuran apabila pengawasan hanya mengandalkan pemantauan visual secara manual. Tingginya pelanggaran batas kecepatan yang tidak terdeteksi secara dini dapat berdampak langsung pada meningkatnya potensi kecelakaan lalu lintas serta kemacetan di jalan raya. Di sisi lain, pemantauan manual membutuhkan tenaga petugas yang banyak, tidak efisien untuk operasional 24 jam, dan pemasangan sensor perangkat keras khusus seperti radar speed gun di setiap titik jalan membutuhkan biaya infrastruktur yang sangat mahal. Kondisi ini menunjukkan perlunya inovasi berbasis teknologi Computer Vision dan kecerdasan buatan untuk membantu proses pelacakan gerak, penghitungan kendaraan, serta estimasi kecepatan secara otomatis sejak tahap pemantauan awal.",
        align="both", left_indent=720, space_after=360
    ))

    paras.append(p_xml("1.2 Tujuan", align="left", bold=True, sz=24, space_before=120, space_after=200))
    tujuan_items = [
        "1. Mengembangkan sistem Computer Vision berbasis algoritma Optical Flow (Sparse Lucas-Kanade dan Dense Gunnar Farneback) serta MOG2 Background Subtraction yang mampu mendeteksi dan melacak pergerakan objek maupun kendaraan secara otomatis dengan tingkat akurasi dan frame rate yang tinggi.",
        "2. Meningkatkan efisiensi proses pemantauan kecepatan dan penghitungan volume kendaraan melalui transformasi Planar Homography dan Virtual Tripwire dengan meminimalkan ketergantungan pada pemantauan manual maupun sensor fisik yang memakan waktu, biaya, dan tenaga kerja.",
        "3. Mengurangi tingkat kesalahan pemantauan dan distorsi perspektif kamera dalam mengestimasi kecepatan objek bergerak di jalan raya sehingga dapat memetakan perpindahan piksel ke satuan metrik dunia nyata (km/jam dan cm/detik) secara konsisten.",
        "4. Mendukung pengelolaan sistem transportasi cerdas (Intelligent Transportation System) yang lebih berkelanjutan melalui pemanfaatan teknologi berbasis website untuk membantu pemantauan arus dan kecepatan kendaraan secara real-time sejak tahap awal."
    ]
    for item in tujuan_items:
        paras.append(p_xml(item, align="both", left_indent=1080, hanging=360, space_after=200))

    paras.append(p_xml("1.3 Prediksi Manfaat", align="left", bold=True, sz=24, space_before=240, space_after=200))
    manfaat_items = [
        "1. Peningkatan akurasi pelacakan gerak dan estimasi kecepatan kendaraan",
        "2. Pengurangan biaya investasi sensor fisik pemantau lalu lintas",
        "3. Peningkatan efisiensi operasional pemantauan arus dan volume kendaraan",
        "4. Optimalisasi analisis performa algoritma Sparse Lucas-Kanade dan Dense Farneback",
        "5. Mendukung kebijakan keselamatan jalan raya dan manajemen lalu lintas cerdas",
        "6. Meningkatkan kesadaran masyarakat terhadap pentingnya pemantauan kecepatan dan ketertiban lalu lintas."
    ]
    for item in manfaat_items:
        paras.append(p_xml(item, align="both", left_indent=1080, hanging=360, space_after=160))

    paras.append(p_xml("1.4.2 Laporan Akhir", align="left", bold=False, sz=24, left_indent=720, space_before=240, space_after=200))
    paras.append(p_xml(
        "Hasil akhir ini adalah sebuah aplikasi berbasis web (Motion Tracker & Optical Flow Speed Estimator) yang mampu mendeteksi pergerakan objek, melacak lintasan kendaraan, menghitung jumlah objek yang melintasi garis batas (Virtual Tripwire), serta mengestimasi kecepatan gerak dalam satuan km/jam maupun cm/detik secara real-time. Aplikasi dapat dijalankan secara lokal menggunakan server Flask maupun Streamlit dan diakses melalui browser. Pengguna dapat memilih sumber video melalui panel kontrol pada halaman utama, yaitu Live Webcam Stream, Benchmark Video Replay (5 skenario lalu lintas), atau mengunggah video melalui tombol unggah file. Sistem kemudian memproses setiap frame video menggunakan pipeline MOG2 Background Subtraction, Optical Flow (Sparse Lucas-Kanade atau Dense Gunnar Farneback), dan transformasi Planar Homography, lalu menampilkan hasil pelacakan beserta telemetri FPS, latensi, jumlah kendaraan, dan kecepatan objek secara langsung. Pengujian melibatkan lima skenario video lalu lintas terstandarisasi dan pengujian kamera web langsung. Hasilnya menunjukkan bahwa sistem dapat beroperasi dengan sangat baik, di mana metode Sparse Lucas-Kanade mencapai kecepatan 175–197 FPS dengan latensi sekitar 5 ms dan akurasi penghitungan kendaraan (Tripwire Count) mencapai 100% PASS pada seluruh skenario uji. Namun, tingkat akurasi estimasi kecepatan sangat bergantung pada ketepatan kalibrasi empat titik zona Planar Homography dan geometri kelengkungan jalan.",
        align="both", left_indent=720, first_line=720, space_after=200
    ))
    paras.append(p_xml(
        "Pengembangan selanjutnya dapat dilakukan dengan menambahkan fitur kalibrasi homografi otomatis berbasis deteksi marka lajur jalan, memperluas variasi skenario pengujian pada berbagai kondisi cuaca, serta mengembangkan sistem agar dapat terhubung dengan jaringan CCTV daring dan diakses pada perangkat mobile.",
        align="both", left_indent=720, first_line=720, space_after=360
    ))

    paras.append(p_xml("1.4.3 Prototipe", align="left", bold=False, sz=24, left_indent=720, space_before=120, space_after=200))
    paras.append(p_xml("Gambar 1:", align="left", bold=False, sz=24, left_indent=1080, space_after=120))
    paras.append(img_xml("rIdImg1", 1, "Gambar1_SparseLK", cx_emu=4800000, cy_emu=3800000, left_indent=720))

    paras.append(p_xml("Gambar 2:", align="left", bold=False, sz=24, left_indent=1080, space_before=120, space_after=120))
    paras.append(img_xml("rIdImg2", 2, "Gambar2_DenseFarneback", cx_emu=4800000, cy_emu=3800000, left_indent=720))

    paras.append(p_xml("Penjelasan:", align="left", bold=False, sz=24, left_indent=1080, space_before=120, space_after=80))
    paras.append(p_xml(
        "Ketika sistem menerima dan memproses urutan frame video yang mengandung objek atau kendaraan bergerak, modul MOG2 Background Subtraction dan algoritma Optical Flow akan menganalisis perubahan posisi piksel antar-frame dan memetakannya melalui matriks Planar Homography. Pada gambar pertama, sistem menjalankan algoritma Sparse Lucas-Kanade yang melacak titik sudut berfitur kontras tinggi (Shi-Tomasi corners) pada kendaraan di dalam Road Homography Zone, memberikan kotak deteksi (bounding box), jejak lintasan hijau, menghitung kendaraan saat melintasi garis merah Virtual Tripwire, serta menampilkan output estimasi kecepatan kendaraan dalam satuan km/jam dengan throughput tinggi (~183 FPS). Sebaliknya pada gambar kedua, sistem menggunakan algoritma Dense Gunnar Farneback untuk memproses skenario multi-kendaraan dengan menghitung medan vektor aliran optik (panah vektor kuning) pada seluruh piksel citra secara menyeluruh, melacak setiap objek secara simultan dengan ID masing-masing, serta memperbarui penghitung Tripwire dan estimasi kecepatan secara otomatis.",
        align="both", left_indent=1080, first_line=720, space_after=360
    ))

    paras.append(p_xml("1.4.4 Akun Media Sosial", align="left", bold=False, sz=24, left_indent=720, space_before=120, space_after=160))
    paras.append(p_xml("1.4.4.1 Instagram", align="left", bold=False, sz=24, left_indent=1080, space_after=160))
    paras.append(p_xml("- [Nama Anggota 1]: @[username_ig_1]", align="left", bold=False, sz=24, left_indent=1800, space_after=120))
    paras.append(p_xml("- [Nama Anggota 2]: @[username_ig_2]", align="left", bold=False, sz=24, left_indent=1800, space_after=120))
    paras.append(p_xml("- [Nama Anggota 3]: @[username_ig_3]", align="left", bold=False, sz=24, left_indent=1800, space_after=360))

    # ==================== BAB 2. TINJAUAN PUSTAKA ====================
    paras.append(p_xml("BAB 2. TINJAUAN PUSTAKA", align="center", bold=True, sz=24, space_before=240, space_after=360))

    paras.append(p_xml("2.1 Pelacakan Gerak Objek dan Estimasi Kecepatan Lalu Lintas", align="left", bold=True, sz=24, space_before=120, space_after=200))
    paras.append(p_xml(
        "Pelacakan gerak objek (motion tracking) dan estimasi kecepatan merupakan proses analisis urutan citra video untuk mengidentifikasi posisi objek bergerak dari waktu ke waktu serta mengukur laju perpindahannya di dunia nyata. Objek yang dipantau dalam sistem lalu lintas umumnya meliputi kendaraan bermotor yang melintas pada lajur jalan lurus, jalan menikung, kondisi pencahayaan rendah (malam hari), maupun kondisi multi-kendaraan. Sementara itu, pada mode kamera dekat (webcam), objek yang dilacak dapat berupa gerakan tangan atau benda di depan kamera dengan satuan kecepatan sentimeter per detik (cm/s).",
        align="both", left_indent=720, space_after=200
    ))
    paras.append(p_xml(
        "Pengukuran perpindahan objek yang hanya mengandalkan jarak piksel mentah pada citra 2D dapat menimbulkan kesalahan estimasi akibat distorsi perspektif kamera, di mana objek yang berada dekat dengan lensa tampak bergerak lebih jauh dibandingkan objek yang berada dekat dengan cakrawala. Oleh karena itu, diperlukan sistem yang mengombinasikan deteksi gerak latar depan, pencocokan identitas objek antar-frame (centroid tracking), garis penghitung virtual (virtual tripwire), serta kalibrasi geometri bidang jalan untuk mendukung pemantauan lalu lintas yang akurat dan efektif.",
        align="both", left_indent=720, space_after=360
    ))

    paras.append(p_xml("2.2 Kecerdasan Buatan (AI), Computer Vision, dan Proses Kerjanya", align="left", bold=True, sz=24, space_before=120, space_after=200))
    paras.append(p_xml(
        "Kecerdasan buatan (AI) dan Computer Vision adalah bidang ilmu komputer yang memungkinkan sistem untuk melihat, mengidentifikasi, dan mengekstraksi informasi bermakna dari citra digital maupun aliran video layaknya penglihatan manusia. Penggunaan Computer Vision mencakup berbagai bidang strategis seperti sistem transportasi cerdas (Intelligent Transportation Systems), kendaraan otonom, pengawasan keamanan publik, robotika, hingga otomasi industri. Proses kerja sistem Computer Vision pada analisis gerak dimulai dari akuisisi frame video secara beruntun, praproses peredaman derau (Gaussian Blur), pemisahan objek bergerak dari latar belakang statis menggunakan algoritma Gaussian Mixture-based Background/Foreground Segmentation (MOG2), hingga pembersihan bayangan dan derau melalui operasi morfologi. Pengimplementasian Computer Vision pada masa kini tidak hanya terbatas pada pemrosesan luring (offline), tetapi telah terintegrasi pada platform berbasis website dan perangkat kamera pengawas yang memproses aliran video secara langsung (real-time) untuk membantu pengambilan keputusan secara cepat dan otomatis.",
        align="both", left_indent=720, space_after=360
    ))

    paras.append(p_xml("2.3 Algoritma Optical Flow dan Transformasi Planar Homography", align="left", bold=True, sz=24, space_before=120, space_after=200))
    paras.append(p_xml(
        "Optical Flow (aliran optik) adalah metode estimasi gerak pada citra digital yang menghitung pola perpindahan semu piksel atau fitur visual di antara dua frame berurutan berdasarkan asumsi kekekalan intensitas cahaya (brightness constancy). Dalam sistem pelacakan gerak ini, digunakan dua algoritma Optical Flow yang dikombinasikan dengan transformasi Planar Homography. Pertama, Sparse Lucas-Kanade melacak titik-titik sudut berfitur kontras tinggi yang dideteksi menggunakan algoritma Shi-Tomasi secara piramidal, sehingga memberikan kecepatan komputasi yang sangat tinggi dan latensi rendah. Kedua, Dense Gunnar Farneback menghitung medan vektor perpindahan pada seluruh piksel citra melalui pendekatan ekspansi polinomial kuadratik, sehingga mampu memvisualisasikan arah dan besaran gerak secara menyeluruh dalam ruang warna HSV maupun kisi vektor.",
        align="both", left_indent=720, space_after=200
    ))
    paras.append(p_xml(
        "Tahapan berikutnya dalam estimasi kecepatan adalah transformasi Planar Homography, yaitu pemetaan proyektif menggunakan matriks transformasi 3x3 yang mengubah koordinat piksel 2D (u, v) di dalam zona kalibrasi jalan (berukuran fisik 35,0 meter x 7,5 meter) menjadi koordinat metrik dunia nyata (X, Y). Pendekatan ini memungkinkan sistem menghitung jarak perpindahan fisik dalam satuan meter per selang waktu frame (dt = 1/FPS) dan mengonversinya menjadi kecepatan kilometer per jam (km/h) secara otomatis disertai penghalusan Exponential Moving Average.",
        align="both", left_indent=720, space_after=360
    ))

    paras.append(p_xml("2.4 Website sebagai Media Implementasi Sistem", align="left", bold=True, sz=24, space_before=120, space_after=200))
    paras.append(p_xml(
        "Website merupakan platform yang memungkinkan sistem pemantauan visual diakses secara luas dan interaktif melalui browser. Penggunaan website sebagai media implementasi memudahkan pengguna dalam memilih sumber umpan video (kamera langsung, video benchmark lalu lintas, maupun unggahan video), mengganti algoritma Optical Flow secara langsung, serta mengatur posisi garis penghitung kendaraan (Tripwire) tanpa perlu memodifikasi kode program. Selain itu, aplikasi web bersifat fleksibel dan lintas platform.",
        align="both", left_indent=720, space_after=200
    ))
    paras.append(p_xml(
        "Dalam penelitian ini, website dibangun menggunakan arsitektur Flask (dengan streaming video MJPEG dan REST API) serta dasbor Streamlit yang berfungsi sebagai antarmuka pengguna (Head-Up Display / HUD) untuk menghubungkan pengguna dengan mesin pemrosesan OpenCV di sisi server. Dengan demikian, proses pemantauan gerak, penghitungan kendaraan, dan evaluasi perbandingan algoritma dapat dilakukan secara efisien dan mudah digunakan oleh masyarakat maupun pengelola lalu lintas.",
        align="both", left_indent=720, space_after=360
    ))

    paras.append(p_xml("2.5 Kinerja Sistem Pelacakan Gerak dan Estimasi Kecepatan", align="left", bold=True, sz=24, space_before=120, space_after=200))
    paras.append(p_xml(
        "Kinerja sistem pelacakan gerak dan estimasi kecepatan menunjukkan tingkat keberhasilan serta efisiensi komputasi sistem dalam mendeteksi objek bergerak, menghitung jumlah lintasan kendaraan, dan mengestimasi laju kecepatan pada berbagai skenario. Pengukuran kinerja dilakukan untuk memastikan bahwa sistem yang dikembangkan mampu berjalan secara real-time sekaligus memberikan hasil estimasi yang akurat dan konsisten.",
        align="both", left_indent=720, space_after=200
    ))
    paras.append(p_xml(
        "Beberapa indikator utama yang digunakan dalam evaluasi kinerja sistem ini antara lain kecepatan pemrosesan frame per detik (Mean FPS), waktu tunda pemrosesan per frame (Latency dalam milidetik), persentase kesalahan estimasi kecepatan terhadap data acuan sebenarnya (Speed Error % terhadap Ground Truth), serta ketepatan jumlah penghitungan garis batas (Tripwire Count). Evaluasi komparatif antara algoritma Sparse Lucas-Kanade dan Dense Farneback ini penting untuk mengetahui sejauh mana sistem berbasis website dan Computer Vision dapat diandalkan dalam mendukung pemantauan lalu lintas cerdas.",
        align="both", left_indent=720, space_after=360
    ))

    # ==================== BAB 3. TAHAP PELAKSANAAN ====================
    paras.append(p_xml("BAB 3. TAHAP PELAKSANAAN", align="center", bold=True, sz=24, space_before=240, space_after=240))
    paras.append(p_xml(
        "Tahapan pelaksanaan penelitian dan pengembangan produk ini dilakukan secara bertahap dan sistematis untuk memastikan bahwa produk berbasis Python dan OpenCV yang dikembangkan dapat berfungsi dengan baik dan mencapai tujuan yang diharapkan. Setiap tahapan dirancang saling berkesinambungan, dimulai dari pengumpulan data skenario hingga evaluasi kinerja dan penyempurnaan produk akhir.",
        align="both", left_indent=0, space_after=360
    ))

    paras.append(p_xml("3.1 Pengumpulan Data Sekunder", align="left", bold=True, sz=24, space_before=120, space_after=200))
    paras.append(p_xml(
        "Tahap awal pelaksanaan dimulai dengan pengumpulan data sekunder yang relevan sebagai dasar perancangan sistem. Data yang dikumpulkan meliputi referensi ilmiah, jurnal, dokumentasi algoritma Computer Vision (OpenCV), serta dataset video skenario lalu lintas beserta parameter kecepatan acuan (ground_truth_traffic.json). Dataset pengujian mencakup lima skenario kondisi lalu lintas, yaitu Baseline Traffic (50 km/jam), E1: High Speed (90 km/jam), E2: Curved Lane Turn (45 km/jam), E3: Night / Low Light (50 km/jam), dan E4: Multi-Vehicle Crossing (55 km/jam). Data ini digunakan untuk memahami karakteristik pergerakan objek serta menentukan pendekatan kalibrasi homografi yang tepat dalam pengembangan sistem berbasis Python.",
        align="both", left_indent=720, space_after=360
    ))

    paras.append(p_xml("3.2 Penyusunan Desain Teknis Sistem", align="left", bold=True, sz=24, space_before=120, space_after=200))
    paras.append(p_xml(
        "Pada tahap ini dilakukan penyusunan desain teknis sistem yang akan dikembangkan. Desain mencakup alur kerja pemrosesan frame video (praproses Gaussian Blur, segmentasi latar depan MOG2, ekstraksi fitur Shi-Tomasi, perhitungan Optical Flow Sparse Lucas-Kanade dan Dense Farneback, serta proyeksi Planar Homography), perancangan arsitektur program modular berbasis Python (motion_pipeline.py, app.py, server.py, live_camera.py, dan benchmark.py), serta pembagian fungsi antara antarmuka pengguna berbasis web dan mesin pelacakan di sisi server. Selain itu, ditentukan pula library dan framework Python yang digunakan, seperti OpenCV (cv2), NumPy, Pandas, Matplotlib, Flask, dan Streamlit untuk mendukung proses deteksi gerak serta estimasi kecepatan secara real-time.",
        align="both", left_indent=720, space_after=360
    ))

    paras.append(p_xml("3.3 Pembuatan dan Implementasi Produk", align="left", bold=True, sz=24, space_before=120, space_after=200))
    paras.append(p_xml(
        "Tahap pembuatan produk dilakukan dengan mengimplementasikan desain teknis ke dalam bentuk program berbasis Python. Proses ini meliputi pengembangan modul ekstraksi siluet objek bergerak menggunakan MOG2 disertai penapisan bayangan (shadow removal) dan operasi morfologi, implementasi matriks transformasi perspektif jalan (cv2.getPerspectiveTransform) untuk konversi piksel ke meter, pencocokan identitas objek antar-frame berbasis jarak Euclidean terdekat, serta integrasi sistem dengan antarmuka web Flask dan Streamlit. Produk yang dihasilkan mampu menerima input berupa aliran kamera langsung (webcam) maupun rekaman video lalu lintas dan menampilkan visualisasi kotak deteksi, jejak lintasan, jumlah kendaraan pada Virtual Tripwire, serta estimasi kecepatan secara otomatis.",
        align="both", left_indent=720, space_after=360
    ))

    paras.append(p_xml("3.4 Pengujian Keandalan Sistem", align="left", bold=True, sz=24, space_before=120, space_after=200))
    paras.append(p_xml(
        "Pengujian sistem dilakukan secara sistematis menggunakan modul benchmark otomatis (benchmark.py) terhadap lima skenario video uji untuk memastikan keandalan, akurasi estimasi kecepatan, dan kecepatan pemrosesan (FPS) produk yang dikembangkan. Berdasarkan hasil pengujian pada benchmark_metrics.csv, kedua algoritma berhasil mendeteksi dan menghitung kendaraan yang melewati garis tripwire dengan tingkat keberhasilan 100% (Status: PASS pada seluruh skenario). Algoritma Sparse Lucas-Kanade mencatatkan throughput sangat tinggi dengan rata-rata 175,6 hingga 197,4 FPS dan latensi 5,1–5,7 ms, sedangkan Dense Farneback berjalan pada 6,7 hingga 8,9 FPS (latensi 112,5–148,5 ms) karena memproses seluruh piksel citra. Dari sisi ketepatan estimasi kecepatan, tingkat kesalahan (Speed Error) terendah dicapai pada skenario kecepatan tinggi E1 (error 9,0% dari acuan 90 km/jam) dan skenario multi-kendaraan E4 (error 10,5% dari acuan 55 km/jam), sehingga kelayakan dan karakteristik trade-off kedua algoritma dapat dianalisis secara objektif.",
        align="both", left_indent=720, space_after=360
    ))

    paras.append(p_xml("3.5 Evaluasi dan Prediksi Penerimaan Pengguna", align="left", bold=True, sz=24, space_before=120, space_after=200))
    paras.append(p_xml(
        "Tahap evaluasi dilakukan untuk menilai sejauh mana produk dapat diterima dan digunakan dengan mudah oleh pengguna. Evaluasi dilakukan melalui uji coba interaktif pada antarmuka web, baik menggunakan simulasi lima skenario lalu lintas maupun pengujian langsung menggunakan webcam. Kehadiran fitur pengaturan algoritma secara real-time, penggeser posisi tripwire, indikator warna kecepatan (hijau untuk laju normal dan oranye untuk laju tinggi), serta tabel dan grafik perbandingan performa memberikan pengalaman visual yang intuitif. Hasil evaluasi ini digunakan untuk memprediksi tingkat penerimaan pengguna terhadap sistem pemantauan berbasis Computer Vision serta mengidentifikasi potensi pengembangan lebih lanjut pada infrastruktur jalan raya.",
        align="both", left_indent=720, space_after=360
    ))

    paras.append(p_xml("3.6 Fase Akhir dan Penyempurnaan Produk", align="left", bold=True, sz=24, space_before=120, space_after=200))
    paras.append(p_xml(
        "Pada fase akhir, dilakukan penyempurnaan produk berdasarkan hasil pengujian benchmark dan evaluasi penggunaan yang telah dilakukan. Perbaikan difokuskan pada peningkatan stabilitas pembacaan kecepatan menggunakan Exponential Moving Average (0,6 kecepatan sebelumnya + 0,4 kecepatan saat ini) dan pembatasan nilai outlier, peningkatan ketahanan deteksi objek melalui penapisan bayangan MOG2, serta penambahan dukungan akses kamera ganda (native DirectShow dan HTML5 Browser Webcam). Tahap ini bertujuan untuk menghasilkan produk berbasis Python yang stabil, akurat, layak digunakan, dan siap untuk diimplementasikan sesuai dengan tujuan penelitian.",
        align="both", left_indent=720, space_after=360
    ))

    body_content = "\n".join(paras)

    document_xml = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"
            xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
  <w:body>
{body_content}
    <w:sectPr>
      <w:pgSz w:w="11906" w:h="16838"/>
      <w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1800" w:header="720" w:footer="720" w:gutter="0"/>
    </w:sectPr>
  </w:body>
</w:document>'''

    styles_xml = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:docDefaults>
    <w:rPrDefault>
      <w:rPr>
        <w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>
        <w:sz w:val="24"/>
        <w:szCs w:val="24"/>
        <w:lang w:val="id-ID"/>
      </w:rPr>
    </w:rPrDefault>
    <w:pPrDefault>
      <w:pPr>
        <w:spacing w:after="160" w:line="360" w:lineRule="auto"/>
      </w:pPr>
    </w:pPrDefault>
  </w:docDefaults>
  <w:style w:type="paragraph" w:default="1" w:styleId="Normal">
    <w:name w:val="Normal"/>
    <w:qFormat/>
  </w:style>
</w:styles>'''

    content_types_xml = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Default Extension="png" ContentType="image/png"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
  <Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
</Types>'''

    root_rels_xml = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>'''

    doc_rels_xml = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rIdStyles" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
  <Relationship Id="rIdImg1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/gambar1.png"/>
  <Relationship Id="rIdImg2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/gambar2.png"/>
</Relationships>'''

    with zipfile.ZipFile(output_path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types_xml)
        zf.writestr("_rels/.rels", root_rels_xml)
        zf.writestr("word/document.xml", document_xml)
        zf.writestr("word/styles.xml", styles_xml)
        zf.writestr("word/_rels/document.xml.rels", doc_rels_xml)
        zf.write(img1_path, "word/media/gambar1.png")
        zf.write(img2_path, "word/media/gambar2.png")

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.abspath(__file__))
    img1, img2 = generate_prototype_images(base_dir)
    out_docx_1 = os.path.join(base_dir, "Laporan_Motion_Tracker.docx")
    out_docx_2 = os.path.join(os.path.dirname(base_dir), "Laporan_Motion_Tracker.docx")
    build_docx(out_docx_1, img1, img2)
    build_docx(out_docx_2, img1, img2)
    print(f"Generated DOCX successfully:\n- {out_docx_1}\n- {out_docx_2}")
