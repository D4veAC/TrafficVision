# PROPOSAL ASSURANCE OF LEARNING
# COMPUTER VISION / ARTIFICIAL INTELLIGENCE

## Pengembangan Website Berbasis Optical Flow dan Planar Homography untuk Pelacakan Gerak, Penghitungan Kendaraan, dan Estimasi Kecepatan Real-Time

**LO:**
- LO 5 - Apply various computer vision and learning algorithms to solve real-world problems
- LO 6 - Analyze the role of Ethical and Reliable Systems in Artificial Intelligence & Computer Vision

**Disusun Oleh:**
- [Nama Anggota 1] - [NIM 1]
- [Nama Anggota 2] - [NIM 2]
- [Nama Anggota 3] - [NIM 3]

**Kelas:**
[Nama Kelas]

**Dosen:**
[Nama Dosen]

**BINA NUSANTARA UNIVERSITY**  
**Odd Semester - Academic Year 2025/2026**  
Jl. Raya Kb. Jeruk No.27, RT.1/RW.9, Kemanggisan, Kec. Palmerah, Kota Jakarta Barat, Daerah Khusus Ibukota Jakarta 11530

---

## BAB 1. PENDAHULUAN

### 1.1 Latar Belakang
Pertumbuhan jumlah kendaraan bermotor di Indonesia terus mengalami peningkatan yang signifikan setiap tahunnya, sehingga menimbulkan tantangan besar dalam manajemen lalu lintas, pengawasan batas kecepatan, dan keselamatan jalan raya. Berdasarkan data Korlantas Polri dan Badan Pusat Statistik (BPS), peningkatan volume kendaraan yang tidak diimbangi dengan sistem pemantauan lalu lintas otomatis menyebabkan tingginya angka pelanggaran batas kecepatan dan kecelakaan lalu lintas. Pemantauan arus kendaraan dan pengukuran kecepatan secara konvensional masih banyak bergantung pada pengawasan petugas di lapangan atau penggunaan perangkat sensor perangkat keras khusus seperti radar *speed gun* dan sensor induktif bawah aspal yang memerlukan biaya instalasi serta pemeliharaan yang sangat mahal.

Semakin padat arus kendaraan di jalan raya, semakin besar pula potensi kelalaian dan keterbatasan akurasi apabila pemantauan dilakukan secara manual oleh manusia. Pemantauan manual membutuhkan tenaga operasional yang banyak, tidak dapat beroperasi secara konsisten selama 24 jam penuh di berbagai kondisi pencahayaan, serta rentan terhadap kesalahan pencatatan (*human error*). Di sisi lain, infrastruktur kamera pengawas (CCTV) sudah banyak terpasang di berbagai ruas jalan, namun sebagian besar hanya dimanfaatkan untuk perekaman pasif tanpa analitik cerdas. Kondisi ini menunjukkan perlunya inovasi berbasis teknologi *Computer Vision* yang mampu memanfaatkan umpan video kamera secara langsung (*real-time*) untuk mendeteksi pergerakan objek, menghitung jumlah kendaraan yang melintas, serta mengestimasi kecepatan secara otomatis dan efisien sejak tahap pemantauan awal.

### 1.2 Tujuan
1. Mengembangkan sistem *Computer Vision* berbasis algoritma *Optical Flow* (*Sparse Lucas-Kanade* dan *Dense Gunnar Farneback*) serta segmentasi latar belakang (*MOG2 Background Subtraction*) yang mampu mendeteksi dan melacak pergerakan objek maupun kendaraan secara otomatis dengan akurasi dan kecepatan pemrosesan (*frame rate*) yang tinggi.
2. Menerapkan metode transformasi *Planar Homography* untuk memetakan perpindahan koordinat piksel 2D pada citra kamera menjadi jarak fisik dunia nyata (dalam satuan meter), sehingga sistem dapat mengestimasi kecepatan objek secara akurat dalam satuan km/jam (untuk lalu lintas) atau cm/detik (untuk kamera web).
3. Meningkatkan efisiensi pemantauan dan penghitungan volume kendaraan melalui fitur garis batas virtual (*Virtual Tripwire Line-Crossing Counter*) guna meminimalkan ketergantungan pada pemantauan manual maupun sensor fisik berbiaya tinggi.
4. Mendukung sistem transportasi cerdas (*Intelligent Transportation System*) yang berkelanjutan melalui penyediaan antarmuka berbasis website interaktif yang dapat memvisualisasikan lintasan gerak (*trajectory trails*), kecepatan objek, dan metrik performa secara *real-time*.

### 1.3 Prediksi Manfaat
1. Peningkatan efisiensi dan akurasi dalam pemantauan kecepatan serta penghitungan volume kendaraan secara otomatis.
2. Pengurangan biaya infrastruktur pemantauan lalu lintas dengan memanfaatkan kamera standar tanpa memerlukan sensor radar khusus di setiap titik jalan.
3. Peningkatan responsivitas operasional manajemen lalu lintas melalui visualisasi data telemetri (FPS, latensi, jumlah kendaraan, dan kecepatan rata-rata) secara langsung (*real-time*).
4. Penyediaan data analitik pergerakan dan perbandingan performa algoritma (*Sparse Lucas-Kanade* vs *Dense Farneback*) sebagai dasar pengambilan keputusan teknis pada sistem pemantauan berbasis *edge computing*.
5. Mendukung kebijakan keselamatan jalan raya dan penegakan batas kecepatan melalui deteksi dini kendaraan yang melaju di atas batas kecepatan aman.
6. Meningkatkan kesadaran pengguna dan masyarakat terhadap pemanfaatan teknologi *Computer Vision* dalam mewujudkan sistem pemantauan lalu lintas yang modern dan terintegrasi.

### 1.4.2 Laporan Akhir
Hasil akhir dari proyek ini adalah sebuah aplikasi berbasis web (*Motion Tracker & Optical Flow Speed Estimator*) yang dibangun menggunakan bahasa pemrograman Python dengan dukungan antarmuka Flask dan Streamlit. Aplikasi ini mampu mendeteksi objek bergerak, melacak lintasan pergerakannya (*centroid tracking*), menghitung jumlah objek yang melewati garis batas (*virtual tripwire*), serta mengestimasi kecepatan gerak objek secara *real-time*. Aplikasi dapat dijalankan secara lokal dan diakses melalui *browser*. Pengguna dapat memilih tiga mode sumber video, yaitu *Live Webcam Stream* (kamera langsung), *Benchmark Video Replay* (lima skenario video lalu lintas: *Baseline 50 km/h*, *High Speed 90 km/h*, *Curved Lane Turn*, *Night / Low Light*, dan *Multi-Vehicle Crossing*), atau mengunggah file video kustom (.mp4/.avi).

Selain itu, pengguna dapat memilih algoritma *Optical Flow* yang ingin digunakan (*Sparse Lucas-Kanade* atau *Dense Gunnar Farneback*) serta mengatur posisi garis *tripwire* secara interaktif. Sistem kemudian memproses setiap *frame* video dan menampilkan visualisasi berupa *bounding box*, ID objek, jejak lintasan (*trajectory trail*), vektor arah gerak, estimasi kecepatan, serta panel telemetri performa (FPS dan latensi). Hasil pengujian menunjukkan bahwa sistem beroperasi dengan sangat baik: algoritma *Sparse Lucas-Kanade* mampu mencapai kecepatan pemrosesan rata-rata 175–197 FPS dengan latensi sekitar 5,1–5,7 ms, sedangkan *Dense Farneback* menghasilkan visualisasi medan gerak menyeluruh pada setiap piksel. Akurasi estimasi kecepatan sangat bergantung pada ketepatan kalibrasi zona *Planar Homography* dan kondisi lintasan jalan. Pengembangan selanjutnya dapat dilakukan dengan menambahkan fitur kalibrasi homografi otomatis, memperluas variasi skenario cuaca ekstrem, serta mengintegrasikan sistem penyimpanan basis data daring untuk pemantauan skala kota.

### 1.4.3 Prototipe
**Gambar 1:**  
*(Lampirkan tangkapan layar aplikasi saat menjalankan mode Benchmark Video Replay / Traffic dengan metode Sparse Lucas-Kanade, menampilkan Road Homography Zone, Virtual Tripwire, Bounding Box kendaraan beserta estimasi kecepatan km/h)*

**Gambar 2:**  
*(Lampirkan tangkapan layar aplikasi saat menjalankan metode Dense Gunnar Farneback / Live Webcam Stream atau tab Benchmark Comparison antara Sparse Lucas-Kanade dan Dense Farneback)*

**Penjelasan:**  
Ketika sistem menerima dan memproses urutan *frame* video baik dari rekaman lalu lintas maupun kamera web (*webcam*), modul *MOG2 Background Subtraction* terlebih dahulu memisahkan siluet objek yang bergerak dari latar belakang statis dan menekan gangguan bayangan. Selanjutnya, algoritma *Optical Flow* menganalisis perpindahan ciri visual antar-*frame*. Pada tampilan pertama (mode lalu lintas dengan *Sparse Lucas-Kanade*), sistem melacak titik-titik sudut berfitur kontras tinggi (*Shi-Tomasi corners*) pada kendaraan, memetakan perpindahan koordinat piksel di dalam zona kalibrasi (*Road Homography Zone*) ke jarak dunia nyata (meter), lalu menampilkan kotak deteksi berwarna hijau untuk kecepatan normal (< 70 km/jam) atau oranye untuk kecepatan tinggi disertai ID kendaraan, jejak lintasan hijau, dan nilai kecepatan dalam satuan km/jam. Setiap kendaraan yang titik pusatnya (*centroid*) melewati garis merah *Virtual Tripwire* akan otomatis menambah angka penghitung kendaraan (*Tripwire Count*). Sebaliknya, pada pengujian dengan algoritma *Dense Gunnar Farneback* maupun mode kamera langsung (*Live Webcam*), sistem menghitung vektor perpindahan pada seluruh piksel secara menyeluruh dan menampilkan kecepatan pergerakan objek dalam satuan cm/detik (untuk *webcam*) atau km/jam (untuk lalu lintas) beserta metrik FPS dan latensi pemrosesan secara *real-time*.

### 1.4.4 Akun Media Sosial
#### 1.4.4.1 Instagram
- [Nama Anggota 1]: @[username_ig_1]
- [Nama Anggota 2]: @[username_ig_2]
- [Nama Anggota 3]: @[username_ig_3]

---

## BAB 2. TINJAUAN PUSTAKA

### 2.1 Pelacakan Gerak Objek dan Estimasi Kecepatan Lalu Lintas
Pelacakan gerak objek (*motion tracking*) dan estimasi kecepatan merupakan komponen krusial dalam pengawasan visual otomatis dan *Intelligent Transportation Systems* (ITS). Pelacakan gerak bertujuan untuk mengidentifikasi keberadaan objek bergerak pada setiap *frame* video dan menghubungkan posisi objek yang sama dari waktu ke waktu sehingga terbentuk lintasan pergerakan (*trajectory*). Sementara itu, estimasi kecepatan bertujuan menghitung laju perpindahan fisik objek berdasarkan perubahan posisi dalam rentang waktu tertentu ($\Delta t$).

Tanpa adanya sistem pelacakan dan kalibrasi perspektif yang tepat, pergerakan objek pada video hanya terukur dalam satuan piksel per *frame*, yang nilainya mengalami distorsi perspektif (objek yang dekat dengan kamera tampak bergerak lebih cepat dibandingkan objek yang jauh). Oleh karena itu, diperlukan kombinasi antara algoritma ekstraksi objek latar depan (*foreground segmentation*), estimasi aliran optik (*optical flow*), dan transformasi geometri bidang (*planar homography*) agar sistem dapat melacak multi-objek, menghitung jumlah lintasan pada garis batas (*tripwire*), serta mengonversi perpindahan piksel menjadi satuan kecepatan metrik dunia nyata (km/jam atau cm/detik) secara akurat.

### 2.2 Computer Vision dan Proses Kerjanya dalam Analisis Video
*Computer Vision* (visi komputer) adalah cabang ilmu komputer dan kecerdasan buatan yang memungkinkan sistem komputer untuk mengekstraksi, mengolah, dan memahami informasi bermakna dari citra digital maupun urutan video layaknya sistem penglihatan manusia. Pemanfaatan *Computer Vision* telah diterapkan secara luas di berbagai bidang, seperti pengawasan lalu lintas cerdas, kendaraan otonom, robotika, keamanan publik, hingga otomasi industri.

Proses kerja sistem *Computer Vision* dalam analisis pergerakan video dimulai dari akuisisi deretan *frame* citra secara berurutan, dilanjutkan dengan tahap praproses (*preprocessing*) seperti konversi ruang warna ke derajat keabuan (*grayscale*) dan penghalusan derau menggunakan *Gaussian Blur*. Tahap berikutnya adalah segmentasi latar depan menggunakan pemodelan latar belakang adaptif (*Gaussian Mixture Model* / MOG2) serta operasi morfologi untuk mengisolasi kontur objek yang bergerak. Selanjutnya, sistem menghitung vektor pergerakan menggunakan algoritma *Optical Flow*, mencocokkan identitas objek antar-*frame* berdasarkan jarak *centroid* terdekat, melakukan transformasi koordinat melalui matriks homografi, hingga akhirnya menyajikan hasil analisis dalam bentuk anotasi visual dan metrik kecepatan secara *real-time*.

### 2.3 Algoritma Optical Flow dan Transformasi Planar Homography
*Optical Flow* (aliran optik) adalah pola pergerakan semu dari kecerahan piksel objek di antara dua *frame* video yang berurutan akibat pergerakan objek atau kamera. Dalam proyek ini, diterapkan dua pendekatan utama *Optical Flow* beserta kalibrasi geometri:

1. **Sparse Optical Flow (Lucas-Kanade dengan Shi-Tomasi Corners):** Pendekatan ini terlebih dahulu mendeteksi titik-titik sudut yang memiliki kontras tinggi menggunakan detektor *Shi-Tomasi* (`cv2.goodFeaturesToTrack`), kemudian melacak perpindahan titik-titik tersebut secara piramidal menggunakan metode *Lucas-Kanade* (`cv2.calcOpticalFlowPyrLK`). Pendekatan *sparse* sangat efisien secara komputasi karena hanya memproses titik fitur terpilih.
2. **Dense Optical Flow (Gunnar Farneback):** Pendekatan ini menghitung medan vektor perpindahan untuk seluruh piksel di dalam citra menggunakan ekspansi polinomial kuadratik (`cv2.calcOpticalFlowFarneback`). Besaran (*magnitude*) dan sudut arah (*angle*) pergerakan setiap piksel dapat divisualisasikan ke dalam ruang warna HSV maupun kisi panah vektor (*vector field arrows*).
3. **Transformasi Planar Homography:** Untuk mengubah koordinat piksel 2D $(u, v)$ pada bidang jalan menjadi koordinat fisik dunia nyata $(X, Y)$ dalam satuan meter, digunakan matriks homografi $H_{road}$ berukuran $3 \times 3$ yang diperoleh dari empat titik kalibrasi perspektif jalan (*road quadrilateral*):
   $$s \begin{bmatrix} X \\ Y \\ 1 \end{bmatrix} = H_{road} \begin{bmatrix} u \\ v \\ 1 \end{bmatrix}$$
   Berdasarkan jarak Euclidean di dunia nyata $\Delta d = \sqrt{(X_2 - X_1)^2 + (Y_2 - Y_1)^2}$ selama selang waktu $\Delta t = 1 / \text{FPS}$, kecepatan kendaraan dapat dihitung dengan rumus $v = (\Delta d / \Delta t) \times 3,6\text{ km/jam}$ dan diperhalus menggunakan *exponential moving average*.

### 2.4 Website sebagai Media Implementasi Sistem
Website merupakan platform antarmuka yang memungkinkan sistem pemantauan visual diakses secara fleksibel, interaktif, dan lintas perangkat melalui *browser*. Dalam pengembangan proyek `motion_tracker` ini, implementasi berbasis web disediakan melalui dua arsitektur yang saling melengkapi, yaitu aplikasi berbasis **Flask** (dengan *streaming* MJPEG berkinerja tinggi dan REST API) serta dasbor interaktif berbasis **Streamlit**.

Penggunaan website sebagai media implementasi memudahkan pengguna dalam mengganti sumber video (*live webcam*, skenario video *benchmark*, atau unggah video kustom), beralih antara algoritma *Sparse Lucas-Kanade* dan *Dense Farneback* secara langsung, mengatur posisi vertikal *virtual tripwire*, serta memantau grafik perbandingan performa tanpa perlu mengubah kode program. Website berfungsi sebagai antarmuka pengguna (*Head-Up Display* / HUD) yang menjembatani interaksi pengguna dengan *pipeline* pemrosesan *Computer Vision* di sisi *server* secara efisien.

### 2.5 Kinerja Sistem Pelacakan Gerak dan Estimasi Kecepatan
Kinerja sistem pelacakan gerak dan estimasi kecepatan menunjukkan tingkat keandalan, ketepatan, dan efisiensi komputasi sistem dalam memproses aliran video pada berbagai kondisi lingkungan. Pengukuran kinerja dilakukan untuk memastikan bahwa algoritma yang diimplementasikan mampu berjalan secara *real-time* sekaligus memberikan estimasi kecepatan dan penghitungan objek yang konsisten.

Beberapa indikator utama yang digunakan dalam evaluasi kinerja sistem pada proyek ini meliputi:
1. **Kecepatan Pemrosesan (*Throughput* / FPS) dan Latensi (ms):** Mengukur berapa banyak *frame* per detik yang dapat diproses oleh CPU serta waktu tunda per *frame* (milidetik).
2. **Persentase Kesalahan Estimasi Kecepatan (*Speed Error %*):** Mengukur selisih relatif antara kecepatan hasil estimasi sistem (km/jam) terhadap kecepatan acuan sebenarnya (*Ground Truth* dalam `ground_truth_traffic.json`).
3. **Akurasi Penghitungan Garis Batas (*Tripwire Count*):** Memverifikasi ketepatan sistem dalam menghitung jumlah kendaraan yang melintasi garis *virtual tripwire* pada berbagai skenario (kecepatan normal, kecepatan tinggi, lintasan melengkung, kondisi malam/minim cahaya, dan multi-kendaraan).

---

## BAB 3. TAHAP PELAKSANAAN

Tahapan pelaksanaan penelitian dan pengembangan produk `motion_tracker` ini dilakukan secara bertahap dan sistematis untuk memastikan bahwa aplikasi berbasis Python dan OpenCV yang dikembangkan dapat berfungsi secara *real-time* dan mencapai tujuan yang diharapkan. Setiap tahapan dirancang saling berkesinambungan, dimulai dari pengumpulan data dan skenario uji hingga evaluasi kinerja sistem dan penyempurnaan produk akhir.

### 3.1 Pengumpulan Data Sekunder dan Pembuatan Dataset Skenario Uji
Tahap awal pelaksanaan dimulai dengan pengumpulan referensi ilmiah terkait algoritma *Optical Flow* (*Lucas-Kanade* dan *Gunnar Farneback*), segmentasi latar belakang *MOG2*, serta geometri *Planar Homography*. Selain studi literatur, disiapkan pula perangkat video skenario lalu lintas beserta data acuan (*ground truth*) pada direktori `data/` dan modul `video_generator.py`. Dataset pengujian mencakup lima skenario terstandarisasi dengan parameter kecepatan acuan (*ground truth*), yaitu:
1. *Baseline Traffic* (kecepatan acuan 50,0 km/jam),
2. *E1: High Speed* (kecepatan acuan 90,0 km/jam),
3. *E2: Curved Lane Turn* (lintasan menikung, kecepatan acuan 45,0 km/jam),
4. *E3: Night / Low Light* (kondisi malam/minim cahaya, kecepatan acuan 50,0 km/jam), dan
5. *E4: Multi-Vehicle Crossing* (lintasan multi-kendaraan, kecepatan acuan 55,0 km/jam).

### 3.2 Penyusunan Desain Teknis Sistem
Pada tahap ini dilakukan perancangan arsitektur teknis sistem berbasis Python yang modular. Desain teknis membagi sistem ke dalam empat komponen utama:
1. **Modul Inti Pemrosesan Visi (`motion_pipeline.py`):** Mengintegrasikan praproses *Gaussian Blur*, segmentasi latar depan *MOG2* dan morfologi, ekstraksi *Optical Flow* (*Sparse* & *Dense*), transformasi *Planar Homography* (`cv2.getPerspectiveTransform` dan `cv2.perspectiveTransform`), pelacakan *centroid* multi-objek, penghalusan kecepatan (*moving average*), serta logika *Virtual Tripwire*.
2. **Modul Antarmuka Web Interaktif (`app.py` dan `server.py`):** Menyediakan antarmuka berbasis Streamlit (`app.py`) dan peladen web mandiri berbasis Flask (`server.py` beserta `templates/index.html`, `static/app.js`, dan `static/style.css`) yang mendukung *streaming* MJPEG dan pemrosesan kamera langsung dari *browser* maupun *DirectShow*.
3. **Modul Kamera Desktop Mandiri (`live_camera.py`):** Menyediakan mode eksekusi langsung berbasis jendela OpenCV dengan latensi sangat rendah.
4. **Modul Evaluasi dan *Benchmarking* (`benchmark.py`):** Mengotomatisasi pengujian kelima skenario video untuk kedua algoritma serta menghasilkan laporan metrik (`.csv`) dan grafik perbandingan (`.png`).

### 3.3 Pembuatan dan Implementasi Produk
Tahap pembuatan produk dilakukan dengan mengimplementasikan desain teknis ke dalam kode program Python menggunakan pustaka `OpenCV (cv2)`, `NumPy`, `Pandas`, `Matplotlib`, `Flask`, dan `Streamlit`. Pada kelas `MotionPipeline`, diterapkan pembentukan matriks homografi dari zona empat titik jalan ke dimensi fisik dunia nyata ($35,0\text{ m} \times 7,5\text{ m}$). Selanjutnya diimplementasikan algoritma deteksi kontur objek bergerak, pelacakan sudut *Shi-Tomasi* dengan *Pyramidal Lucas-Kanade*, perhitungan medan aliran padat *Farneback* dengan konversi warna HSV, serta pencocokan objek antar-*frame* berdasarkan jarak Euclidean terdekat. Seluruh hasil pemrosesan digabungkan ke dalam kanvas visual (*overlay* HUD) yang menampilkan zona homografi, garis *tripwire*, kotak deteksi, jejak lintasan, kecepatan per objek, dan statistik FPS secara otomatis.

### 3.4 Pengujian Keandalan Sistem
Pengujian keandalan sistem dilakukan secara kuantitatif menggunakan skrip `benchmark.py` terhadap kelima skenario video uji untuk membandingkan kinerja algoritma *Sparse Lucas-Kanade* dan *Dense Farneback* terhadap data *Ground Truth*. Hasil pengujian yang tersimpan pada `results/benchmark_metrics.csv` menunjukkan bahwa:
- Seluruh 10 pengujian (5 skenario $\times$ 2 algoritma) berhasil mendeteksi dan menghitung kendaraan yang melewati *tripwire* dengan tepat (**Status: PASS**, *Tripwire Count* = 100% sesuai).
- Dari sisi kecepatan komputasi (*throughput*), **Sparse Lucas-Kanade** mencapai rata-rata **175,6 hingga 197,4 FPS** dengan latensi sangat rendah (**5,1 – 5,7 ms**), sedangkan **Dense Farneback** berjalan pada rata-rata **6,7 hingga 8,9 FPS** dengan latensi **112,5 – 148,5 ms** karena menghitung ekspansi polinomial pada seluruh piksel citra.
- Dari sisi akurasi estimasi kecepatan, kesalahan relatif (*Speed Error*) terendah dicapai pada skenario *E1: High Speed (90 km/h)* sebesar **9,0%** (estimasi 81,9 km/jam) dan *E4: Multi-Vehicle Crossing (55 km/h)* sebesar **10,5%** (estimasi 60,8 km/jam), sedangkan tantangan terbesar terdapat pada skenario jalan menikung (*E2: Curved Lane Turn*) dengan *error* **34,1%** akibat perubahan sudut vektor terhadap bidang homografi lurus.

### 3.5 Evaluasi dan Prediksi Penerimaan Pengguna
Tahap evaluasi dilakukan melalui uji coba penggunaan antarmuka web secara langsung, baik menggunakan *replay* video skenario lalu lintas maupun pengujian interaktif di depan *webcam*. Penyediaan kontrol interaktif pada *sidebar* (pemilihan sumber video, pergantian algoritma secara *real-time*, penggeser posisi *tripwire*, serta tombol *reset counter*) dan indikator warna kecepatan memberikan kemudahan bagi pengguna awam maupun praktisi teknis dalam memahami cara kerja sistem. Hasil evaluasi ini menunjukkan bahwa aplikasi memiliki tingkat penerimaan pengguna yang tinggi sebagai prototipe pemantauan lalu lintas cerdas maupun media pembelajaran *Computer Vision*, serta memiliki potensi besar untuk dikembangkan lebih lanjut pada sistem kamera pengawas jalan raya sesungguhnya.

### 3.6 Fase Akhir dan Penyempurnaan Produk
Pada fase akhir, dilakukan penyempurnaan produk berdasarkan hasil pengujian keandalan dan evaluasi antarmuka. Perbaikan difokuskan pada tiga aspek utama:
1. **Stabilitas Estimasi Kecepatan:** Penerapan *Exponential Moving Average* ($0,6 \cdot v_{\text{prev}} + 0,4 \cdot v_{\text{curr}}$) dan pembatasan nilai ekstrem (*clamping* hingga maksimum 180 km/jam) untuk meredam fluktuasi deteksi *bounding box* antar-*frame*.
2. **Ketahanan Deteksi Latar Depan:** Penambahan penapisan bayangan (*shadow thresholding* pada nilai > 200) dan operasi morfologi (*opening* dan *dilation*) pada masker *MOG2* agar bayangan kendaraan tidak terdeteksi sebagai objek terpisah.
3. **Fleksibilitas Akses Kamera & Antarmuka:** Penyediaan dukungan ganda melalui *backend* DirectShow (`cv2.CAP_DSHOW`) dan penangkap kamera berbasis *browser* HTML5 pada server Flask, sehingga produk berbasis Python ini berjalan stabil, responsif, dan siap diimplementasikan sesuai dengan tujuan penelitian.
