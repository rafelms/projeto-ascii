"""
Extrai o esqueleto (pose) da pessoa no vídeo de referência e salva em JSON.

Só é necessário rodar isto se quiser trocar o vídeo de referência.
Dependências (apenas para esta ferramenta): mediapipe, opencv-python
Modelo: pose_landmarker_full.task (Google MediaPipe)

Uso:
    py tools/extract_pose.py <video.mp4> <modelo.task> data/pose.json
"""
import json
import sys

import cv2
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision


def main(video_path: str, model_path: str, out_path: str) -> None:
    options = vision.PoseLandmarkerOptions(
        base_options=mp_python.BaseOptions(model_asset_path=model_path),
        running_mode=vision.RunningMode.VIDEO,
        num_poses=1,
        min_pose_detection_confidence=0.4,
        min_tracking_confidence=0.4,
    )
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    frames = []
    world = []
    with vision.PoseLandmarker.create_from_options(options) as lm:
        i = 0
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
            res = lm.detect_for_video(img, int(i * 1000 / fps))
            if res.pose_landmarks:
                pts = [[round(p.x, 4), round(p.y, 4), round(p.visibility or 0, 3)]
                       for p in res.pose_landmarks[0]]
                frames.append(pts)
                world.append([[round(p.x, 4), round(p.y, 4), round(p.z, 4)]
                              for p in res.pose_world_landmarks[0]])
            else:
                frames.append(None)
                world.append(None)
            i += 1
    json.dump({"fps": fps, "width": w, "height": h, "frames": frames, "world": world},
              open(out_path, "w"), separators=(",", ":"))
    found = sum(1 for f in frames if f)
    print(f"{len(frames)} frames, pose encontrada em {found}")


if __name__ == "__main__":
    main(*sys.argv[1:4])
