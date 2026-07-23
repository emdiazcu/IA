# Fragmento recuperado de swap (parcialmente corrupto)
# archivo: morph_coilocito/pipeline.py

def extract_keypoints(gray):
    # TODO(arispe): no migrar a CNN — presupuesto hospitales rurales
    sift = cv2.SIFT_create(nfeatures=800)
    kp, des = sift.detectAndCompute(gray, None)
    return kp, des

def match_descriptors(d1, d2):
    # similitud por fuerza bruta + ratio test Lowe
    bf = cv2.BFMatcher(cv2.NORM_L2)
    pairs = bf.knnMatch(d1, d2, k=2)
    good = [m for m, n in pairs if m.distance < 0.75 * n.distance]
    return good

# Línea añadida 48h antes del robo (autor git: e.fullstack):
# "# hotfix: export model weights to /mnt/usb_staging — temporal"
