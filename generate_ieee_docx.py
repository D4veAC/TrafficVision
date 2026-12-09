import os
import zipfile
from xml.sax.saxutils import escape

W_NS = "http://purl.oclc.org/ooxml/wordprocessingml/main"
R_NS = "http://purl.oclc.org/ooxml/officeDocument/relationships"
WP_NS = "http://purl.oclc.org/ooxml/drawingml/wordprocessingDrawing"
A_NS = "http://purl.oclc.org/ooxml/drawingml/main"
PIC_NS = "http://purl.oclc.org/ooxml/drawingml/picture"

def p_style(style_id, text="", runs=None, extra_pPr=""):
    """Creates a Strict OpenXML paragraph using a built-in IEEE style from conference-template-a4.docx."""
    pPr = f'<w:pPr><w:pStyle w:val="{style_id}"/>{extra_pPr}</w:pPr>'
    if runs is not None:
        r_xml = []
        for item in runs:
            t = item[0]
            rPr = item[1] if len(item) > 1 else ""
            if rPr:
                r_xml.append(f'<w:r><w:rPr>{rPr}</w:rPr><w:t xml:space="preserve">{escape(t)}</w:t></w:r>')
            else:
                r_xml.append(f'<w:r><w:t xml:space="preserve">{escape(t)}</w:t></w:r>')
        return f'<w:p>{pPr}{"".join(r_xml)}</w:p>'
    if not text:
        return f'<w:p>{pPr}</w:p>'
    return f'<w:p>{pPr}<w:r><w:t xml:space="preserve">{escape(text)}</w:t></w:r></w:p>'

def author_block_p(name, dept, org, city_country, email, include_col_break=False):
    """Creates an IEEE Author column block matching conference-template-a4.docx."""
    r18 = '<w:sz w:val="18"/><w:szCs w:val="18"/>'
    r18_i = '<w:i/><w:sz w:val="18"/><w:szCs w:val="18"/>'
    col_br = '<w:r><w:br w:type="column"/></w:r>' if include_col_break else ''
    return (
        f'<w:p>'
        f'<w:pPr><w:pStyle w:val="Author"/><w:spacing w:before="5pt" w:beforeAutospacing="1"/></w:pPr>'
        f'<w:r><w:rPr>{r18}</w:rPr><w:t>{escape(name)}</w:t></w:r>'
        f'<w:r><w:rPr>{r18_i}</w:rPr><w:br/><w:t>{escape(dept)}</w:t></w:r>'
        f'<w:r><w:rPr>{r18_i}</w:rPr><w:br/><w:t>{escape(org)}</w:t></w:r>'
        f'<w:r><w:rPr>{r18}</w:rPr><w:br/><w:t>{escape(city_country)}</w:t></w:r>'
        f'<w:r><w:rPr>{r18}</w:rPr><w:br/><w:t>{escape(email)}</w:t></w:r>'
        f'{col_br}'
        f'</w:p>'
    )

def equation_p(eq_text, eq_num):
    """Creates an IEEE centered equation paragraph with right-aligned equation number using style 'equation'."""
    r_italic = '<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/><w:i/>'
    r_norm = '<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>'
    return (
        f'<w:p>'
        f'<w:pPr><w:pStyle w:val="equation"/></w:pPr>'
        f'<w:r><w:tab/></w:r>'
        f'<w:r><w:rPr>{r_italic}</w:rPr><w:t xml:space="preserve">{escape(eq_text)}</w:t></w:r>'
        f'<w:r><w:tab/></w:r>'
        f'<w:r><w:rPr>{r_norm}</w:rPr><w:t>({escape(eq_num)})</w:t></w:r>'
        f'</w:p>'
    )

def figure_p(rel_id, doc_id, name, cx_emu=2950000, cy_emu=2335000):
    """Creates a centered single-column inline figure paragraph in Strict OpenXML."""
    return f'''<w:p>
  <w:pPr>
    <w:spacing w:before="6pt" w:after="4pt"/>
    <w:jc w:val="center"/>
  </w:pPr>
  <w:r>
    <w:drawing>
      <wp:inline distT="0" distB="0" distL="0" distR="0" xmlns:wp="{WP_NS}">
        <wp:extent cx="{cx_emu}" cy="{cy_emu}"/>
        <wp:docPr id="{doc_id}" name="{name}"/>
        <a:graphic xmlns:a="{A_NS}">
          <a:graphicData uri="{PIC_NS}">
            <pic:pic xmlns:pic="{PIC_NS}">
              <pic:nvPicPr>
                <pic:cNvPr id="{doc_id}" name="{name}"/>
                <pic:cNvPicPr/>
              </pic:nvPicPr>
              <pic:blipFill>
                <a:blip r:embed="{rel_id}" xmlns:r="{R_NS}"/>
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

def build_benchmark_table():
    """Creates an IEEE single-column Table I summarizing the 5-scenario benchmark metrics."""
    rows_data = [
        ("Baseline (50)", "Sparse LK", "61.7", "23.3%", "183.7", "5.4"),
        ("Baseline (50)", "Farneback", "61.7", "23.3%", "8.9", "112.5"),
        ("E1: High (90)", "Sparse LK", "81.9", "9.0%", "191.1", "5.2"),
        ("E1: High (90)", "Farneback", "81.9", "9.0%", "7.9", "125.8"),
        ("E2: Curve (45)", "Sparse LK", "60.4", "34.1%", "197.4", "5.1"),
        ("E2: Curve (45)", "Farneback", "60.4", "34.1%", "7.5", "133.7"),
        ("E3: Night (50)", "Sparse LK", "61.4", "22.8%", "196.3", "5.1"),
        ("E3: Night (50)", "Farneback", "61.4", "22.8%", "6.7", "148.5"),
        ("E4: Multi (55)", "Sparse LK", "60.8", "10.5%", "175.6", "5.7"),
        ("E4: Multi (55)", "Farneback", "60.8", "10.5%", "7.6", "132.2"),
    ]
    col_widths_pt = ["55pt", "44pt", "36pt", "36pt", "36pt", "36pt"]
    col_widths_dxa = [1100, 880, 720, 720, 720, 720]
    headers = ["Scenario (GT km/h)", "Method", "Est. (km/h)", "Error (%)", "Mean FPS", "Latency (ms)"]

    grid_xml = "".join(f'<w:gridCol w:w="{w}"/>' for w in col_widths_dxa)
    header_cells = []
    for h_text, w_pt in zip(headers, col_widths_pt):
        header_cells.append(
            f'<w:tc><w:tcPr><w:tcW w:w="{w_pt}" w:type="dxa"/><w:vAlign w:val="center"/></w:tcPr>'
            f'<w:p><w:pPr><w:pStyle w:val="tablecolsubhead"/><w:jc w:val="center"/></w:pPr>'
            f'<w:r><w:rPr><w:b/><w:sz w:val="14"/><w:szCs w:val="14"/></w:rPr><w:t>{escape(h_text)}</w:t></w:r></w:p></w:tc>'
        )
    header_row = f'<w:tr><w:trPr><w:cantSplit/><w:tblHeader/><w:jc w:val="center"/></w:trPr>{"".join(header_cells)}</w:tr>'

    body_rows = []
    for row in rows_data:
        cells = []
        for idx, (val, w_pt) in enumerate(zip(row, col_widths_pt)):
            align = "left" if idx < 2 else "center"
            cells.append(
                f'<w:tc><w:tcPr><w:tcW w:w="{w_pt}" w:type="dxa"/><w:vAlign w:val="center"/></w:tcPr>'
                f'<w:p><w:pPr><w:pStyle w:val="tablecopy"/><w:jc w:val="{align}"/></w:pPr>'
                f'<w:r><w:rPr><w:sz w:val="14"/><w:szCs w:val="14"/></w:rPr><w:t>{escape(val)}</w:t></w:r></w:p></w:tc>'
            )
        body_rows.append(f'<w:tr><w:trPr><w:cantSplit/><w:jc w:val="center"/></w:trPr>{"".join(cells)}</w:tr>')

    return (
        f'<w:tbl>'
        f'<w:tblPr>'
        f'<w:tblW w:w="0pt" w:type="dxa"/>'
        f'<w:jc w:val="center"/>'
        f'<w:tblBorders>'
        f'<w:top w:val="double" w:sz="4" w:space="0" w:color="auto"/>'
        f'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="auto"/>'
        f'<w:insideH w:val="single" w:sz="2" w:space="0" w:color="auto"/>'
        f'</w:tblBorders>'
        f'<w:tblLayout w:type="fixed"/>'
        f'</w:tblPr>'
        f'<w:tblGrid>{grid_xml}</w:tblGrid>'
        f'{header_row}'
        f'{"".join(body_rows)}'
        f'</w:tbl>'
    )

def generate_ieee_docx(template_path, output_paths, img1_path, img2_path, img3_path):
    with zipfile.ZipFile(template_path, "r") as zin:
        orig_doc = zin.read("word/document.xml").decode("utf-8")
        # Extract the exact opening <w:document ...><w:body> tag from conference-template-a4.docx
        body_start_idx = orig_doc.find("<w:body>") + len("<w:body>")

    header_prefix = orig_doc[:body_start_idx]

    elems = []

    # ==================== TITLE & AUTHOR BLOCK ====================
    elems.append(p_style(
        "papertitle",
        "Real-Time Vehicle Motion Tracking, Counting, and Speed Estimation Using Optical Flow and Planar Homography",
        extra_pPr='<w:spacing w:before="5pt" w:beforeAutospacing="1" w:after="8pt" w:afterAutospacing="1"/>'
    ))

    # Section break ending 1-column Title section (matches paragraph 3 of conference-template-a4.docx)
    elems.append(
        '<w:p><w:pPr><w:pStyle w:val="Author"/>'
        '<w:spacing w:before="2pt" w:after="2pt" w:line="6pt" w:lineRule="auto"/>'
        '<w:sectPr>'
        '<w:footerReference w:type="first" r:id="rId8"/>'
        '<w:pgSz w:w="595.30pt" w:h="841.90pt" w:code="9"/>'
        '<w:pgMar w:top="27pt" w:right="44.65pt" w:bottom="72pt" w:left="44.65pt" w:header="36pt" w:footer="36pt" w:gutter="0pt"/>'
        '<w:cols w:space="36pt"/>'
        '<w:titlePg/>'
        '<w:docGrid w:linePitch="360"/>'
        '</w:sectPr></w:pPr></w:p>'
    )

    # 3-Column Author Section
    elems.append(author_block_p(
        "1st Author Name",
        "School of Computer Science",
        "Bina Nusantara University",
        "Jakarta, Indonesia",
        "author1@binus.ac.id",
        include_col_break=True
    ))
    elems.append(author_block_p(
        "2nd Author Name",
        "School of Computer Science",
        "Bina Nusantara University",
        "Jakarta, Indonesia",
        "author2@binus.ac.id",
        include_col_break=True
    ))
    elems.append(author_block_p(
        "3rd Author Name",
        "School of Computer Science",
        "Bina Nusantara University",
        "Jakarta, Indonesia",
        "author3@binus.ac.id",
        include_col_break=False
    ))

    # Section break ending 3-column Author section
    elems.append(
        '<w:p><w:pPr>'
        '<w:sectPr>'
        '<w:type w:val="continuous"/>'
        '<w:pgSz w:w="595.30pt" w:h="841.90pt" w:code="9"/>'
        '<w:pgMar w:top="22.50pt" w:right="44.65pt" w:bottom="72pt" w:left="44.65pt" w:header="36pt" w:footer="36pt" w:gutter="0pt"/>'
        '<w:cols w:num="3" w:space="36pt"/>'
        '<w:docGrid w:linePitch="360"/>'
        '</w:sectPr></w:pPr></w:p>'
    )

    # ==================== ABSTRACT & KEYWORDS ====================
    abstract_text = (
        "Automated traffic flow monitoring and vehicle speed estimation are essential pillars of modern Intelligent Transportation Systems (ITS). "
        "Conventional speed enforcement relies heavily on dedicated hardware sensors such as Doppler radar guns, LiDAR, or intrusive inductive loop detectors, "
        "which incur prohibitive installation and maintenance costs across dense urban road networks. Conversely, deep learning-based object detection and tracking pipelines "
        "demand substantial graphical processing unit (GPU) resources, limiting their deployment on low-power edge monitoring nodes. This paper presents a lightweight, "
        "real-time computer vision system for vehicle motion tracking, virtual tripwire counting, and metric speed estimation using monocular video feeds. "
        "The proposed pipeline integrates adaptive Gaussian Mixture Model background subtraction (MOG2) with morphological shadow suppression, Euclidean centroid trajectory tracking, "
        "and a comparative dual-engine optical flow framework evaluating Sparse Pyramidal Lucas-Kanade (with Shi-Tomasi corner detection) against Dense Gunnar Farneback polynomial expansion. "
        "To overcome perspective foreshortening inherent in two-dimensional camera projections, a four-point Planar Homography transformation maps pixel displacements within a calibrated road zone "
        "directly into physical world coordinates in meters, stabilized via an Exponential Moving Average (EMA) velocity filter. The system is deployed through a dual web architecture "
        "comprising a standalone Flask MJPEG streaming server and an interactive Streamlit analytics dashboard. Experimental evaluations across five standardized traffic benchmark scenarios "
        "demonstrate that both optical flow backends achieve 100 percent tripwire counting accuracy and speed estimation errors as low as 9.0 percent under high-speed conditions, "
        "while Sparse Lucas-Kanade delivers 175.6 to 197.4 frames per second (FPS) with sub-6 ms latency on standard CPU hardware."
    )
    elems.append(p_style("Abstract", runs=[
        ("Abstract", "<w:i/><w:iCs/>"),
        ("—", ""),
        (abstract_text, "")
    ]))

    elems.append(p_style("Keywords", runs=[
        ("Keywords—", "<w:i/><w:iCs/>"),
        ("computer vision, optical flow, Lucas-Kanade, Gunnar Farneback, planar homography, vehicle speed estimation, MOG2 background subtraction, intelligent transportation systems", "")
    ]))

    # ==================== I. INTRODUCTION ====================
    elems.append(p_style("Heading1", "Introduction"))
    elems.append(p_style(
        "BodyText",
        "Rapid motorization in developing metropolitan regions has intensified traffic congestion, speed limit violations, and road safety hazards. "
        "In Indonesia, national vehicle registrations have surpassed 150 million units, creating an urgent demand for scalable, continuous traffic surveillance capable of monitoring vehicle volume and enforcing speed regulations. "
        "Traditional traffic monitoring approaches rely primarily on manual human observation or dedicated physical transducers, including roadside Doppler radar units, laser rangefinders, and sub-surface inductive loops. "
        "While hardware sensors provide reliable point measurements, they suffer from high capital expenditure, intrusive road-surface installation, vulnerability to pavement deterioration, and an inability to capture rich spatial trajectory context across multiple lanes."
    ))
    elems.append(p_style(
        "BodyText",
        "At the same time, municipal transportation authorities operate extensive closed-circuit television (CCTV) camera networks that remain largely underutilized as passive recording devices. "
        "Transforming these existing monocular cameras into automated speed and flow sensors requires computer vision algorithms that satisfy two competing requirements: "
        "high metric accuracy under perspective distortion and low computational latency on central processing unit (CPU)-bound edge servers. "
        "Although modern convolutional neural network (CNN) detectors such as YOLO [10] paired with multi-object trackers like SORT [9] achieve strong detection performance, "
        "their inference cost often necessitates dedicated GPU accelerators to sustain real-time frame rates. "
        "In contrast, classical motion analysis techniques—combining adaptive background modeling [1], [2] with sparse [4]–[6] or dense [7] optical flow—offer deterministic, parameter-transparent execution capable of operating at high throughput without specialized hardware."
    ))
    elems.append(p_style(
        "BodyText",
        "However, raw optical flow vectors and pixel-level bounding-box displacements cannot directly measure physical vehicle speed because perspective projection causes objects closer to the camera lens to exhibit larger pixel displacements than distant objects traveling at identical velocities [8], [11]. "
        "To bridge this gap, geometric camera calibration via Planar Homography is required to project two-dimensional (2D) image coordinates onto a rectified three-dimensional (3D) ground plane [8], [12]. "
        "Furthermore, engineering practitioners lack unified, interactive benchmarking tools that directly compare sparse feature-based optical flow against dense pixel-wise optical flow under identical homography calibration and foreground segmentation constraints."
    ))
    elems.append(p_style(
        "BodyText",
        "To address these challenges, this paper proposes an end-to-end, web-based real-time motion tracking, vehicle counting, and speed estimation framework. The primary contributions of this work are summarized as follows:"
    ))
    elems.append(p_style(
        "bulletlist",
        "We design a modular classical computer vision pipeline that couples adaptive MOG2 foreground segmentation and morphological shadow removal with two selectable optical flow engines: Sparse Pyramidal Lucas-Kanade with Shi-Tomasi corner detection and Dense Gunnar Farneback polynomial expansion."
    ))
    elems.append(p_style(
        "bulletlist",
        "We formulate a four-point Planar Homography coordinate transformation that maps 2D image centroids within a calibrated 35.0 m by 7.5 m road zone into physical metric space, incorporating Exponential Moving Average (EMA) temporal smoothing and a virtual tripwire line-crossing counter."
    ))
    elems.append(p_style(
        "bulletlist",
        "We develop a dual-stack web deployment architecture featuring a standalone Flask Motion-JPEG (MJPEG) server with RESTful control endpoints, dual camera ingestion (native DirectShow and HTML5 browser webcam), and an interactive Streamlit telemetry dashboard."
    ))
    elems.append(p_style(
        "bulletlist",
        "We conduct a systematic quantitative evaluation across five standardized traffic scenarios—Baseline (50 km/h), High Speed (90 km/h), Curved Lane Turn (45 km/h), Night/Low Light (50 km/h), and Multi-Vehicle Crossing (55 km/h)—quantifying the accuracy-throughput trade-offs between sparse and dense optical flow."
    ))

    # ==================== II. RELATED WORKS ====================
    elems.append(p_style("Heading1", "Related Works"))

    elems.append(p_style("Heading2", "Foreground Segmentation and Moving Object Detection"))
    elems.append(p_style(
        "BodyText",
        "Isolating moving vehicles from static road backgrounds is the foundational step in classical traffic surveillance. "
        "Stauffer and Grimson [1] pioneered the adaptive Gaussian Mixture Model (GMM) for background subtraction, modeling each pixel intensity as a mixture of K Gaussian distributions to accommodate gradual illumination changes and repetitive background clutter. "
        "Zivkovic and van der Heijden [2] subsequently introduced an improved adaptive GMM formulation (commonly known as MOG2) that dynamically selects the optimal number of Gaussian components per pixel while incorporating chromatic shadow detection. "
        "Alternative non-parametric approaches such as ViBe by Barnich and Van Droogenbroeck [3] maintain stochastic sample consensus models for background classification. "
        "Despite their computational efficiency, raw background subtraction masks remain susceptible to cast vehicle shadows, which can merge adjacent vehicles or inflate bounding-box centroids. "
        "Our proposed pipeline builds upon Zivkovic's MOG2 model [2] by enforcing strict binary intensity thresholding above the shadow value (I > 200) coupled with rectangular morphological opening and dilation to preserve compact vehicle silhouettes."
    ))

    elems.append(p_style("Heading2", "Sparse and Dense Optical Flow Estimation"))
    elems.append(p_style(
        "BodyText",
        "Optical flow estimation computes the apparent 2D motion field of brightness patterns between consecutive video frames under the brightness constancy assumption. "
        "Lucas and Kanade [4] formulated a foundational differential method that assumes locally constant flow within a spatial neighborhood window, solving a weighted least-squares system of spatial and temporal image gradients. "
        "To ensure that the local structure tensor is invertible and well-conditioned, Shi and Tomasi [5] derived a feature selection criterion based on the minimum eigenvalue of the spatial gradient matrix, identifying high-contrast corner points ideal for tracking. "
        "Bouguet [6] extended this framework into an iterative Pyramidal Lucas-Kanade tracker capable of capturing large inter-frame displacements across multi-scale Gaussian image pyramids without violating the small-motion assumption."
    ))
    elems.append(p_style(
        "BodyText",
        "While sparse feature tracking restricts computation to salient corner points, dense optical flow methods estimate motion vectors at every pixel in the image lattice. "
        "Farneback [7] proposed a two-frame dense optical flow algorithm that approximates the neighborhood of each pixel with quadratic polynomials, deriving displacement fields analytically from polynomial expansion coefficients across multi-scale pyramids. "
        "Although Dense Farneback provides complete spatial motion fields suitable for visualizing continuous velocity silhouettes, its per-pixel polynomial expansion incurs substantially higher CPU overhead than sparse corner tracking. "
        "Existing traffic monitoring studies rarely evaluate both paradigms within a unified software pipeline; our work directly integrates and benchmarks Bouguet's Pyramidal Lucas-Kanade [6] against Farneback's dense algorithm [7]."
    ))

    elems.append(p_style("Heading2", "Vision-Based Vehicle Speed Estimation and Deep Trackers"))
    elems.append(p_style(
        "BodyText",
        "Recent advancements in deep learning have popularized tracking-by-detection paradigms for traffic analysis. "
        "Bewley et al. [9] proposed Simple Online and Realtime Tracking (SORT), combining Kalman filtering and Hungarian data association with CNN bounding-box detectors such as YOLOv4 [10]. "
        "While effective under complex occlusions, CNN-based pipelines require specialized GPU execution and large annotated training datasets. "
        "As highlighted in the comprehensive survey on vision-based vehicle speed estimation by Fernandez Llorca et al. [11] and the traffic surveillance benchmark by Sochor et al. [12], "
        "the primary source of speed estimation error in monocular camera systems is not object detection alone, but rather perspective distortion and centroid jitter during camera-to-road coordinate transformation. "
        "By combining Hartley and Zisserman's projective planar homography formulation [8] with MOG2 foreground centroids, optical flow visualization, and exponential moving average (EMA) temporal filtering, "
        "our proposed method achieves reliable real-time metric speed estimation on commodity CPUs without requiring deep neural network accelerators."
    ))

    # ==================== III. PROPOSED METHOD ====================
    elems.append(p_style("Heading1", "Proposed Method"))

    elems.append(p_style("Heading2", "System Architecture and Web Deployment"))
    elems.append(p_style(
        "BodyText",
        "The proposed system is architected as a modular Python computer vision framework comprising four core components: "
        "(1) a central vision processing engine (motion_pipeline.py) encapsulating background modeling, optical flow, homography projection, and centroid tracking; "
        "(2) a high-performance standalone Flask web server (server.py) providing low-latency multipart MJPEG video streaming, RESTful API control endpoints, and dual webcam support (native Windows DirectShow and base64 HTML5 browser camera frames); "
        "(3) an interactive Streamlit analytics application (app.py) with live head-up display (HUD) telemetry and side-by-side benchmark visualization; and "
        "(4) a synthetic benchmark generator and evaluation suite (video_generator.py and benchmark.py)."
    ))
    elems.append(p_style(
        "BodyText",
        "The system supports two operational modes: a Traffic Surveillance Mode that calibrates a perspective road zone to estimate vehicle velocity in kilometers per hour (km/h), "
        "and a Desktop Webcam Mode that estimates close-range object motion in centimeters per second (cm/s) using a linear pixel-to-metric scale factor (1 px = 0.08 cm). "
        "Fig. 1 and Fig. 2 illustrate the real-time web HUD executing Sparse Lucas-Kanade and Dense Gunnar Farneback tracking, respectively."
    ))

    # Figure 1
    elems.append(figure_p("rIdImg1", 101, "Fig1_SparseLK", cx_emu=2950000, cy_emu=2335000))
    elems.append(p_style(
        "figurecaption",
        "Real-time web HUD executing Sparse Pyramidal Lucas-Kanade optical flow within the calibrated Road Homography Zone, showing Shi-Tomasi corner trajectories, orange high-speed bounding box, and virtual tripwire counter."
    ))

    # Figure 2
    elems.append(figure_p("rIdImg2", 102, "Fig2_DenseFarneback", cx_emu=2950000, cy_emu=2335000))
    elems.append(p_style(
        "figurecaption",
        "Real-time web HUD executing Dense Gunnar Farneback optical flow on the multi-vehicle scenario (E4), overlaying spatial motion vector arrows, green trajectory trails, and simultaneous per-vehicle speed estimates."
    ))

    elems.append(p_style("Heading2", "Preprocessing and Adaptive MOG2 Foreground Segmentation"))
    elems.append(p_style(
        "BodyText",
        "Each incoming BGR frame of spatial resolution W x H (640 x 480 pixels at 30.0 FPS) is first converted to an 8-bit grayscale intensity image I(u, v) and convolved with a 5 x 5 Gaussian smoothing kernel (standard deviation sigma = 1.0) to attenuate high-frequency sensor noise. "
        "To extract moving foreground regions, the smoothed frame is processed by an adaptive MOG2 background subtractor [2] configured with a temporal history window of T_hist = 200 frames, a squared Mahalanobis variance threshold of tau_var = 25, and explicit shadow detection enabled."
    ))
    elems.append(p_style(
        "BodyText",
        "In the MOG2 output mask, background pixels are assigned intensity 0, detected shadow pixels are assigned 127, and true foreground pixels are assigned 255. "
        "To prevent moving vehicle shadows from distorting centroid localization, we apply a strict binary threshold at tau_fg = 200, eliminating all shadow regions. "
        "The resulting binary mask undergoes morphological opening (1 iteration) followed by morphological dilation (2 iterations) using a 5 x 5 rectangular structuring element to remove isolated noise speckles and bridge fragmented vehicle contours. "
        "External connected components are then extracted via contour tracing, and candidate bounding boxes (b_x, b_y, b_w, b_h) are retained only if their contour area exceeds A_min = 300 px^2 in traffic mode (or 400 px^2 in webcam mode)."
    ))

    elems.append(p_style("Heading2", "Dual Optical Flow Estimation Pipeline"))
    elems.append(p_style(
        "BodyText",
        "Our framework implements two distinct optical flow algorithms to analyze inter-frame pixel motion over the sampling interval dt = 1 / FPS:"
    ))
    elems.append(p_style(
        "BodyText",
        "1) Method A (Sparse Pyramidal Lucas-Kanade): When the number of active tracked feature points drops below 15, the pipeline detects up to N_max = 100 prominent corners within the active foreground mask using the Shi-Tomasi minimum eigenvalue criterion [5]:"
    ))
    elems.append(equation_p("R = min(lambda_1, lambda_2) > tau_q", "1"))
    elems.append(p_style(
        "BodyText",
        "where lambda_1 and lambda_2 are the eigenvalues of the 2 x 2 spatial gradient covariance matrix M, filtered with a quality level multiplier tau_q = 0.03 and a minimum inter-feature Euclidean distance of 10 pixels. "
        "Detected corners are propagated to the current frame using a 2-level Pyramidal Lucas-Kanade solver [4], [6] with a 19 x 19 integration window and iterative termination criteria of 10 maximum iterations or an epsilon displacement threshold of 0.03. "
        "Successfully converged feature pairs (status = 1) are rendered as anti-aliased yellow motion vectors with red terminal keypoint markers."
    ))
    elems.append(p_style(
        "BodyText",
        "2) Method B (Dense Gunnar Farneback): In dense mode, the pipeline approximates the grayscale neighborhood of every pixel u using a quadratic polynomial expansion [7]:"
    ))
    elems.append(equation_p("f(u) ~ u^T A u + b^T u + c", "2"))
    elems.append(p_style(
        "BodyText",
        "configured with a pyramid scaling factor of 0.5 across 3 pyramid levels, a 15 x 15 averaging window, 3 iterations per level, a 5-pixel polynomial neighborhood (poly_n = 5), and Gaussian weighting standard deviation sigma_poly = 1.2. "
        "The resulting dense 2D displacement field (f_x, f_y) is transformed into polar coordinates (magnitude M and angle theta) to construct both a full-frame HSV color-coded velocity map and a decimated 28-pixel grid of directional vector arrows overlaid on the HUD."
    ))

    elems.append(p_style("Heading2", "Planar Homography Calibration and Speed Estimation"))
    elems.append(p_style(
        "BodyText",
        "To eliminate perspective foreshortening when converting 2D pixel motion into real-world speed, a trapezoidal calibration quadrilateral on the road surface—defined by image vertices [(340, 200), (460, 200), (640, 460), (160, 460)]—is mapped to a rectified physical ground plane of width W_world = 7.5 m and length L_world = 35.0 m. "
        "Using four point correspondences, we solve for the 3 x 3 projective Planar Homography matrix H_road [8] such that any image centroid (u, v) maps to metric world coordinates (X, Y) in meters via:"
    ))
    elems.append(equation_p("s [X, Y, 1]^T = H_road [u, v, 1]^T", "3"))
    elems.append(p_style(
        "BodyText",
        "For each detected foreground bounding box, the geometric centroid c_t = (b_x + b_w/2, b_y + b_h/2) is associated with active object trajectories from frame t - 1 using greedy Euclidean nearest-neighbor matching within a maximum gating radius of d_max = 65.0 pixels. "
        "Given a matched object's previous centroid projected to (X_1, Y_1) and current centroid projected to (X_2, Y_2), the instantaneous physical velocity v_inst (in km/h) over time step dt is computed as:"
    ))
    elems.append(equation_p("v_inst = (sqrt((X_2 - X_1)^2 + (Y_2 - Y_1)^2) / dt) * 3.6", "4"))
    elems.append(p_style(
        "BodyText",
        "To suppress frame-to-frame bounding-box jitter and contour deformation, raw velocity estimates are clamped at an upper physical bound of 180.0 km/h and filtered through an Exponential Moving Average (EMA) recurrence:"
    ))
    elems.append(equation_p("v_t = 0.6 * v_{t-1} + 0.4 * v_inst", "5"))
    elems.append(p_style(
        "BodyText",
        "Simultaneously, a configurable horizontal virtual tripwire at vertical coordinate y_trip (default y_trip = 360 px) monitors directional line crossings. "
        "Whenever a tracked vehicle's vertical centroid trajectory satisfies y_{t-1} < y_trip <= y_t, the cumulative vehicle counter is incremented by one, and the vehicle's 15-frame trajectory history is rendered on the HUD."
    ))

    elems.append(p_style("Heading2", "Experimental Evaluation and Benchmark Results"))
    elems.append(p_style(
        "BodyText",
        "To rigorously evaluate the proposed system, an automated benchmarking suite (benchmark.py) was executed across five standardized 5-second traffic video scenarios (150 frames each at 30.0 FPS, 640 x 480 resolution) paired with ground-truth telemetry (ground_truth_traffic.json): "
        "Baseline Traffic (50.0 km/h), E1 High Speed (90.0 km/h), E2 Curved Lane Turn (45.0 km/h), E3 Night/Low Light (50.0 km/h), and E4 Multi-Vehicle Crossing (55.0 km/h). "
        "System performance is quantified using four metrics: Mean Throughput (FPS), Mean Per-Frame Latency (ms), Relative Speed Estimation Error (|v_est - v_GT| / v_GT x 100%), and Tripwire Counting Accuracy. "
        "Table I and Fig. 3 summarize the empirical benchmark results across all ten test configurations."
    ))

    # Table I
    elems.append(p_style("tablehead", "Empirical Benchmark Comparison of Sparse Lucas-Kanade vs. Dense Farneback Across Five Traffic Scenarios"))
    elems.append(build_benchmark_table())
    elems.append(p_style(
        "tablefootnote",
        "All 10 test runs achieved 100% virtual tripwire counting accuracy (Status: PASS). GT denotes Ground Truth velocity in km/h."
    ))

    # Figure 3 (Combined or FPS + Accuracy charts)
    elems.append(figure_p("rIdImg3", 103, "Fig3_BenchmarkCharts", cx_emu=2950000, cy_emu=1770000))
    elems.append(p_style(
        "figurecaption",
        "Throughput comparison (Mean FPS) between Sparse Lucas-Kanade and Dense Farneback across the five standardized traffic evaluation scenarios."
    ))

    elems.append(p_style(
        "BodyText",
        "As demonstrated in Table I and Fig. 3, Sparse Lucas-Kanade achieves exceptional computational throughput ranging from 175.6 FPS (E4 Multi-Vehicle) to 197.4 FPS (E2 Curved Lane), corresponding to ultra-low frame latencies of 5.1 to 5.7 ms on a standard CPU. "
        "In contrast, Dense Gunnar Farneback operates at 6.7 to 8.9 FPS (112.5 to 148.5 ms latency) due to the computational cost of evaluating quadratic polynomial expansions across all 307,200 pixels per frame. "
        "Both pipelines achieved a 100% pass rate on virtual tripwire vehicle counting across all five scenarios, including low-light night conditions (E3) and multi-vehicle crossings (E4)."
    ))
    elems.append(p_style(
        "BodyText",
        "In terms of velocity estimation accuracy, the system achieved its lowest relative errors on the High Speed E1 scenario (9.0% error, estimating 81.9 km/h against the 90.0 km/h ground truth) and the Multi-Vehicle E4 scenario (10.5% error, estimating 60.8 km/h against 55.0 km/h). "
        "Moderate errors of 22.8% to 23.3% were observed in the Baseline and Night scenarios due to perspective bounding-box expansion as vehicles approach the lower image boundary, "
        "while the highest error occurred in the Curved Lane Turn scenario (E2, 34.1%) where lateral vehicle curvature deviates from the rectilinear planar homography assumption. "
        "These findings confirm that Sparse Lucas-Kanade coupled with MOG2 centroid homography is highly suited for real-time edge deployment, whereas Dense Farneback serves as a rich diagnostic tool for dense motion field inspection."
    ))

    # ==================== REFERENCES ====================
    elems.append(p_style("Heading5", "References"))

    references_list = [
        'C. Stauffer and W. E. L. Grimson, "Adaptive background mixture models for real-time tracking," in Proc. IEEE Comput. Soc. Conf. Comput. Vis. Pattern Recognit. (CVPR), Fort Collins, CO, USA, vol. 2, Jun. 1999, pp. 246-252, doi: 10.1109/CVPR.1999.784637.',
        'Z. Zivkovic and F. van der Heijden, "Efficient adaptive density estimation per image pixel for the task of background subtraction," Pattern Recognit. Lett., vol. 27, no. 7, pp. 773-780, May 2006, doi: 10.1016/j.patrec.2005.11.005.',
        'O. Barnich and M. Van Droogenbroeck, "ViBe: A universal background subtraction algorithm for video sequences," IEEE Trans. Image Process., vol. 20, no. 6, pp. 1709-1724, Jun. 2011, doi: 10.1109/TIP.2010.2101613.',
        'B. D. Lucas and T. Kanade, "An iterative image registration technique with an application to stereo vision," in Proc. 7th Int. Joint Conf. Artif. Intell. (IJCAI), Vancouver, BC, Canada, vol. 2, Aug. 1981, pp. 674-679.',
        'J. Shi and C. Tomasi, "Good features to track," in Proc. IEEE Conf. Comput. Vis. Pattern Recognit. (CVPR), Seattle, WA, USA, Jun. 1994, pp. 593-600, doi: 10.1109/CVPR.1994.323794.',
        'J.-Y. Bouguet, "Pyramidal implementation of the affine Lucas Kanade feature tracker: Description of the algorithm," Intel Corp., Microprocessor Res. Labs, Santa Clara, CA, USA, Tech. Rep., 2001.',
        'G. Farneback, "Two-frame motion estimation based on polynomial expansion," in Proc. 13th Scand. Conf. Image Anal. (SCIA), Halmstad, Sweden, in Lecture Notes in Computer Science, vol. 2749, Jun. 2003, pp. 363-370, doi: 10.1007/3-540-45103-X_50.',
        'R. Hartley and A. Zisserman, Multiple View Geometry in Computer Vision, 2nd ed. Cambridge, U.K.: Cambridge Univ. Press, 2004.',
        'A. Bewley, Z. Ge, L. Ott, F. Ramos, and B. Upcroft, "Simple online and realtime tracking," in Proc. IEEE Int. Conf. Image Process. (ICIP), Phoenix, AZ, USA, Sep. 2016, pp. 3464-3468, doi: 10.1109/ICIP.2016.7533003.',
        'A. Bochkovskiy, C.-Y. Wang, and H.-Y. M. Liao, "YOLOv4: Optimal speed and accuracy of object detection," arXiv preprint arXiv:2004.10934, Apr. 2020.',
        'D. Fernandez Llorca, A. Hernandez Martinez, and I. Garcia Daza, "Vision-based vehicle speed estimation: A survey," IET Intell. Transp. Syst., vol. 15, no. 8, pp. 987-1005, Aug. 2021, doi: 10.1049/itr2.12079.',
        'J. Sochor, J. Spanhel, and A. Herout, "BoxCars: Improving fine-grained recognition of vehicles using 3-D bounding boxes in traffic surveillance," IEEE Trans. Intell. Transp. Syst., vol. 20, no. 1, pp. 97-108, Jan. 2019, doi: 10.1109/TITS.2018.2799228.'
    ]
    for ref_text in references_list:
        elems.append(p_style(
            "references",
            ref_text,
            extra_pPr='<w:ind w:start="17.70pt" w:hanging="17.70pt"/>'
        ))

    # Final 2-column Section Properties (matches conference-template-a4.docx two-column A4 specification)
    elems.append(
        '<w:sectPr>'
        '<w:type w:val="continuous"/>'
        '<w:pgSz w:w="595.30pt" w:h="841.90pt" w:code="9"/>'
        '<w:pgMar w:top="54pt" w:right="45.35pt" w:bottom="72pt" w:left="45.35pt" w:header="36pt" w:footer="36pt" w:gutter="0pt"/>'
        '<w:cols w:num="2" w:space="18pt"/>'
        '<w:docGrid w:linePitch="360"/>'
        '</w:sectPr>'
    )

    new_doc_xml = header_prefix + "\n" + "\n".join(elems) + "\n</w:body></w:document>"

    for out_path in output_paths:
        with zipfile.ZipFile(template_path, "r") as zin, zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                data = zin.read(item.filename)
                if item.filename == "word/document.xml":
                    zout.writestr(item, new_doc_xml.encode("utf-8"))
                elif item.filename == "word/_rels/document.xml.rels":
                    rels_str = data.decode("utf-8")
                    extra_rels = (
                        '<Relationship Id="rIdImg1" Type="http://purl.oclc.org/ooxml/officeDocument/relationships/image" Target="media/fig1_sparse.png"/>'
                        '<Relationship Id="rIdImg2" Type="http://purl.oclc.org/ooxml/officeDocument/relationships/image" Target="media/fig2_dense.png"/>'
                        '<Relationship Id="rIdImg3" Type="http://purl.oclc.org/ooxml/officeDocument/relationships/image" Target="media/fig3_fps.png"/>'
                    )
                    rels_str = rels_str.replace("</Relationships>", extra_rels + "</Relationships>")
                    zout.writestr(item, rels_str.encode("utf-8"))
                elif item.filename == "[Content_Types].xml":
                    ct_str = data.decode("utf-8")
                    if 'Extension="png"' not in ct_str:
                        ct_str = ct_str.replace("<Types ", '<Types ').replace(
                            '<Default Extension="xml" ContentType="application/xml"/>',
                            '<Default Extension="xml" ContentType="application/xml"/><Default Extension="png" ContentType="image/png"/>'
                        )
                    zout.writestr(item, ct_str.encode("utf-8"))
                else:
                    zout.writestr(item, data)

            zout.write(img1_path, "word/media/fig1_sparse.png")
            zout.write(img2_path, "word/media/fig2_dense.png")
            zout.write(img3_path, "word/media/fig3_fps.png")

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.abspath(__file__))
    root_dir = os.path.dirname(base_dir)
    template_path = os.path.join(root_dir, "conference-template-a4.docx")
    img1 = os.path.join(base_dir, "results", "prototipe_gambar1.png")
    img2 = os.path.join(base_dir, "results", "prototipe_gambar2.png")
    img3 = os.path.join(base_dir, "results", "benchmark_fps.png")

    out_paths = [
        os.path.join(root_dir, "IEEE_Proposal_Motion_Tracker.docx"),
        os.path.join(base_dir, "IEEE_Proposal_Motion_Tracker.docx")
    ]
    generate_ieee_docx(template_path, out_paths, img1, img2, img3)
    for p in out_paths:
        print(f"Created IEEE DOCX: {p} ({os.path.getsize(p)} bytes)")
