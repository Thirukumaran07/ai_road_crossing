import cv2
import os
import numpy as np

class PeopleDetector:
    def __init__(self, cam_index=0):
        base_path = os.path.dirname(os.path.abspath(__file__))
        prototxt_path = os.path.join(base_path, "deploy.prototxt")
        model_path = os.path.join(base_path, "mobilenet_iter_73000.caffemodel")

        if not os.path.exists(prototxt_path) or not os.path.exists(model_path):
            raise FileNotFoundError("Missing people detection model files in the project folder!")

        self.net = cv2.dnn.readNetFromCaffe(prototxt_path, model_path)
        self.cap = cv2.VideoCapture(cam_index)
        if not self.cap.isOpened():
            print(f"⚠️ People camera {cam_index} not connected.")
            self.cap = None

        self.CLASSES = ["background", "aeroplane", "bicycle", "bird", "boat",
                        "bottle", "bus", "car", "cat", "chair", "cow", "diningtable",
                        "dog", "horse", "motorbike", "person", "pottedplant",
                        "sheep", "sofa", "train", "tvmonitor"]
        self.people_count = 0  # 🔑 store last detected count

    def get_frame(self):
        if not self.cap:
            return None, 0
        ret, frame = self.cap.read()
        if not ret:
            return None, 0

        (h, w) = frame.shape[:2]
        blob = cv2.dnn.blobFromImage(cv2.resize(frame, (300, 300)),
                                     0.007843, (300, 300), 127.5)
        self.net.setInput(blob)
        detections = self.net.forward()

        count = 0
        for i in range(detections.shape[2]):
            conf = detections[0, 0, i, 2]
            if conf > 0.5:
                idx = int(detections[0, 0, i, 1])
                if self.CLASSES[idx] == "person":
                    count += 1
                    box = detections[0, 0, i, 3:7] * np.array([w, h, w, h])
                    (startX, startY, endX, endY) = box.astype("int")
                    cv2.rectangle(frame, (startX, startY), (endX, endY), (0, 255, 0), 2)
                    cv2.putText(frame, "Person", (startX, startY - 10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

        self.people_count = count  # 🔑 update stored count
        cv2.putText(frame, f"Total People: {count}", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
        return frame, count

    def release(self):
        if self.cap:
            self.cap.release()


class VehicleDetector:
    def __init__(self, cam_index=1):
        base_path = os.path.dirname(os.path.abspath(__file__))
        prototxt_path = os.path.join(base_path, "MobileNetSSD_deploy.prototxt")
        model_path = os.path.join(base_path, "MobileNetSSD_deploy.caffemodel")

        if not os.path.exists(prototxt_path) or not os.path.exists(model_path):
            raise FileNotFoundError("Missing vehicle detection model files in the project folder!")

        self.net = cv2.dnn.readNetFromCaffe(prototxt_path, model_path)
        self.cap = cv2.VideoCapture(cam_index)
        if not self.cap.isOpened():
            print(f"⚠️ Vehicle camera {cam_index} not connected.")
            self.cap = None

        self.CLASSES = ["background", "aeroplane", "bicycle", "bird", "boat",
                        "bottle", "bus", "car", "cat", "chair", "cow", "diningtable",
                        "dog", "horse", "motorbike", "person", "pottedplant",
                        "sheep", "sofa", "train", "tvmonitor"]
        self.VEHICLES = {"car", "bus", "motorbike", "truck"}
        self.min_confidence = 0.4
        self.vehicle_count = 0  # 🔑 store last detected count

    def get_frame(self):
        if not self.cap:
            return None, 0
        ret, frame = self.cap.read()
        if not ret:
            return None, 0

        (h, w) = frame.shape[:2]
        blob = cv2.dnn.blobFromImage(cv2.resize(frame, (300, 300)),
                                     0.007843, (300, 300), 127.5)
        self.net.setInput(blob)
        detections = self.net.forward()

        count = 0
        for i in range(detections.shape[2]):
            conf = detections[0, 0, i, 2]
            if conf > self.min_confidence:
                idx = int(detections[0, 0, i, 1])
                label = self.CLASSES[idx]
                if label in self.VEHICLES:
                    count += 1
                    box = detections[0, 0, i, 3:7] * np.array([w, h, w, h])
                    (startX, startY, endX, endY) = box.astype("int")
                    cv2.rectangle(frame, (startX, startY), (endX, endY),
                                  (0, 255, 0), 2)
                    cv2.putText(frame, label, (startX, startY - 10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

        self.vehicle_count = count  # 🔑 update stored count
        cv2.putText(frame, f"Vehicle count: {count}", (20, 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 255), 3)
        return frame, count

    def release(self):
        if self.cap:
            self.cap.release()
