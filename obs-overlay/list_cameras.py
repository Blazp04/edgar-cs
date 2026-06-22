"""Pomocni alat: probaj indexe 0-9 i javi koji video uredjaji rade.
Pokreni:  python list_cameras.py
Onda upisi tocan index u config.py -> CAMERA_INDEX.
"""

import cv2


def main():
    print("Trazim dostupne kamere (DirectShow)...\n")
    found = []
    for i in range(10):
        cap = cv2.VideoCapture(i, cv2.CAP_DSHOW)
        if cap.isOpened():
            ok, frame = cap.read()
            if ok and frame is not None:
                h, w = frame.shape[:2]
                print(f"  index {i}: OK  ({w}x{h})")
                found.append(i)
            else:
                print(f"  index {i}: otvoren ali ne cita frame")
        cap.release()

    print()
    if found:
        print(f"Radni indexi: {found}")
        print("OBS Virtual Camera je obicno jedan od ovih. Postavi ga u config.py.")
    else:
        print("Nijedna kamera nije nadjena. Je li OBS 'Start Virtual Camera' upaljen?")


if __name__ == "__main__":
    main()
