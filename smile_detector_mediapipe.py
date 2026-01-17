
import cv2
import mediapipe as mp
import os

# Setup
video_path = "your_input_video.mp4"
output_dir = "smile_frames_mediapipe"
log_file = os.path.join(output_dir, "smile_log.txt")
os.makedirs(output_dir, exist_ok=True)

# MediaPipe setup
mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(static_image_mode=False, refine_landmarks=True)

# Video capture
cap = cv2.VideoCapture(video_path)
fps = cap.get(cv2.CAP_PROP_FPS)
frame_interval = int(fps * 1)  # Every 1 second
frame_num = 0
smile_count = 0
time_log = []

def is_smiling(landmarks):
    # Landmarks for mouth corners and upper/lower lips
    LEFT = 61
    RIGHT = 291
    TOP = 13
    BOTTOM = 14
    if not landmarks:
        return False
    horiz_dist = abs(landmarks[LEFT].x - landmarks[RIGHT].x)
    vert_dist = abs(landmarks[TOP].y - landmarks[BOTTOM].y)
    ratio = vert_dist / horiz_dist if horiz_dist != 0 else 0
    return ratio > 0.3  # adjust threshold as needed

while True:
    ret, frame = cap.read()
    if not ret:
        break

    if frame_num % frame_interval == 0:
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = face_mesh.process(rgb)
        if result.multi_face_landmarks:
            for face_landmarks in result.multi_face_landmarks:
                if is_smiling(face_landmarks.landmark):
                    timestamp = frame_num / fps
                    time_str = f"{int(timestamp // 60):02}:{int(timestamp % 60):02}"
                    overlay = f"Smile at {time_str}"
                    cv2.putText(frame, overlay, (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0,255,0), 2, cv2.LINE_AA)
                    filename = f"smile_{smile_count}_at_{time_str}.jpg"
                    filepath = os.path.join(output_dir, filename)
                    cv2.imwrite(filepath, frame)
                    log_entry = f"Smile #{smile_count} at {time_str} ({timestamp:.2f}s) - saved as {filename}"
                    print(log_entry)
                    time_log.append(log_entry)
                    smile_count += 1
                    break

    frame_num += 1

cap.release()

# Save log
with open(log_file, "w") as f:
    for entry in time_log:
        f.write(entry + "\n")

print(f"\n✅ Done. {smile_count} smiles saved. Log written to: {log_file}")
