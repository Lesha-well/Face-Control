from ultralytics import YOLO
import cv2
import os
import face_classification
import add_face_detection_for_classification


def check_already_in_ds_and_add(video, id_add):
    project_path = '\\'.join(os.path.realpath(__file__).split('\\')[:-2]) + '\\'
    model_face_detection = YOLO(project_path + 'runs\\detect\\results for face detection\\weights\\best.pt')
    model_face_detection.model.img_size = (540, 540)
    print('МОДЕЛЬ ВыБрана', '\n'*20)
    cap = cv2.VideoCapture(video)
    frame_index = 0
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    step = total_frames // 10  # Т.к. нам нужно 10 фоток
    print(total_frames, step)
    os.makedirs(project_path + 'add\\add check already in ds', exist_ok=True)
    cnt = 0
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
        if frame_index % step == 0:
            results = model_face_detection(frame)
            for result in results:
                boxes = result.boxes.xyxy
                confidences = result.boxes.conf

                for box, confidence in zip(boxes, confidences):
                    if confidence >= 0.8:
                        x1, y1, x2, y2 = map(int, box)
                        face = frame[y1:y2, x1:x2]
                        output_path = project_path + f'add\\add check already in ds\\{cnt}.jpg'
                        cv2.imwrite(output_path, face)
                        print('Я ЗАПИСАЛ')
                        cnt += 1
        frame_index += 1
    id_face = face_classification.prediction(project_path + 'add\\add check already in ds', 'path')  # В этом и была ошибка. id_face никогда не равно 'no', поэтому оно не добавлялось
    if id_face == 'no':  # Если не нашли лицо, то добавляем его в датасет
        # Добавляем в датасет
        add_face_detection_for_classification.start(video, id_add)
        # Дообучаем на изменённом датасете
        # *код дообучения*
        return 'a'
    else:
        return id_face



# Как вызвать в коде бота:
# if задача == добавить в датасет => check_already_in_ds_and_add('Путь до .mp4', {id по которому добавить пользователя, если его нет в датасете})
# Желательно сохранить это видео в папке, в которой сейчас лежит этот скрипт (..face detection good\\add\\{Имя видео})
#
# Вызов check_already_in_ds_and_add вернёт 'Пользователь добавлен', если пользователя не было уже в датасете. Вернёт id пользователя, если он уже добавлен
#
# Не забыть всё импортировать в файл бота
