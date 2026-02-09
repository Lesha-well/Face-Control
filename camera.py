from ultralytics import YOLO
import logging
import cv2
import json


with open('DataBase.json', 'r', encoding='utf-8') as file:
    data = json.load(file)

print('Введите название своей организации: ')
org_name = input()
org_id = data[org_name]['org_id']
org_pass_lvl = data[org_name]['org_pass_lvl']

face_detection = YOLO('results for face detection\\weights\\best.pt')
face_control = YOLO(f'models\\model_{org_id}\\train\\weights\\best.pt')
print('Модели подгружены')


def video_check(n_camera):
    cap = cv2.VideoCapture(n_camera)
    logging.getLogger("ultralytics").setLevel(logging.WARNING)
    print(cap)
    cnt_nn_frame = 0
    cnt_cvoy = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            print('Не удалось считать кадр')
            break
        results_detection = face_detection(frame)
        for result_det in results_detection:
            # Получение координат ограничивающих прямоугольников (boxes_det) лиц и уверенности в этом (confidences_det)
            boxes_det = result_det.boxes.xyxy.cpu().numpy()
            confidences_det = result_det.boxes.conf.cpu().numpy()

            for box_det, confidence_det in zip(boxes_det, confidences_det):
                if confidence_det >= 0.7:
                    # Извлечение координат ограничивающего прямоугольника
                    x1, y1, x2, y2 = map(int, box_det)
                    # Обрезание области с лицом из кадра
                    face = frame[y1:y2, x1:x2]

                    results_clas = face_control(face)
                    for result_clas in results_clas:
                        classes = result_clas.boxes.cls.cpu().numpy()
                        for class_id, conf in zip(classes, result_clas.boxes.conf):
                            if conf >= 0.9:
                                # Тут она должна обращаться к боту, он к бд, и проверять уровень доступа
                                id_face = str(int(class_id)).zfill(4)

                                for name in data[org_name]['members']:
                                    if data[org_name]['members'][name]['id'] == id_face:
                                        pass_lvl = data[org_name]['members'][name]['pass_lvl']
                                        if pass_lvl >= org_pass_lvl:
                                            cnt_cvoy += 1
                                            cnt_nn_frame = 0
                                        else:
                                            cnt_nn_frame += 1
                                            cnt_cvoy = 0
                            else:
                                cnt_nn_frame += 1
                                cnt_cvoy = 0

                    if cnt_cvoy == 7:
                        cnt_cvoy, cnt_nn_frame = 0, 0
                        cv2.imshow(id_face, face)
                        cv2.waitKey(500)
                        cv2.destroyAllWindows()
                        print('Свой')

                    if cnt_nn_frame == 3:
                        cnt_nn_frame, cnt_cvoy = 0, 0
                        cv2.imshow('chujoi', face)
                        cv2.waitKey(500)
                        cv2.destroyAllWindows()
                        print('чужой')  # Это обращение к боту

    cap.release()


video_check()
