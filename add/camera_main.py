import cv2
import logging
from ultralytics import YOLO
from datetime import datetime
from time import sleep


def start(n_camera):
    cap = cv2.VideoCapture(n_camera)
    model_face_detection = YOLO('runs\\detect\\results for face detection\\weights\\best.pt')
    model_face_classification = YOLO('runs\\detect\\results for classification\\results for classification\\weights\\best.pt')
    logging.getLogger('ultralytics').setLevel(logging.WARNING)  # Убираем спам в чат
    print('Модель подгружена')
    cnt_nn_frame = 0  # Счётчик, как долго у нас стоит какой-то no name
    cnt_cvoy = 0
    while True:
        # Считать кадр с камеры
        ret, frame = cap.read()
        if not ret:
            break
        results_det = model_face_detection(frame)
        # Обработка результатов распознавания
        for result_det in results_det:
            # Получение координат ограничивающих прямоугольников (boxes_det) лиц
            boxes_det = result_det.boxes.xyxy  # можно добавить .cpu().numpy()
            confidences_det = result_det.boxes.conf  # можно добавить .cpu().numpy()

            for box_det, confidence_det in zip(boxes_det, confidences_det):
                if confidence_det >= 0.8:
                    # Извлечение координат ограничивающего прямоугольника
                    x1, y1, x2, y2 = map(int, box_det)
                    # Обрезание области с лицом из кадра
                    face = frame[y1:y2, x1:x2]
                    results_clas = model_face_classification(face)
                    for result_clas in results_clas:
                        classes = result_clas.boxes.cls.cpu().numpy()
                        for class_id, conf in zip(classes, result_clas.boxes.conf):
                            if conf >= 0.9:
                                # Тут она должна обращаться к боту, он к бд, и проверять уровень доступа
                                id_face = int(class_id) + 1
                                if id_face:  # Тут вместо 1 - код обращения к боту, передавая id_face, получая уровень доступа
                                    cnt_cvoy += 1
                                    cnt_nn_frame = 0
                                else:
                                    cnt_nn_frame += 1
                                    cnt_cvoy = 0
                            else:
                                cnt_nn_frame += 1
                                cnt_cvoy = 0

            if cnt_cvoy == 10:
                cnt_cvoy,cnt_nn_frame = 0, 0
                cv2.imshow('cvoy', face)
                cv2.waitKey(100)
                print('Свой')

            if cnt_nn_frame == 3:
                cnt_nn_frame, cnt_cvoy = 0, 0
                cv2.imshow('chujoi', face)
                cv2.waitKey(100)
                print('чужой')  # Это обращение к боту

    cap.release()


start('C:\\Users\\Moroz\\Desktop\\face control\\add\\video test2.mp4')
cv2.destroyAllWindows()
