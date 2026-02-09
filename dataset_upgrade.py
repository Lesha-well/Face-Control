import os
import yaml
import cv2
from ultralytics import YOLO


def add_in_dataset(org_id, path_to_video, member_id):

    already_in_dataset = check_already_in_dataset(org_id, path_to_video)
    if already_in_dataset != 'Участник не в DataSet':
        return already_in_dataset

    for paths in (f'datasets\\dataset_{org_id}\\train\\images', f'datasets\\dataset_{org_id}\\train\\labels',
                  f'datasets\\dataset_{org_id}\\valid\\images', f'datasets\\dataset_{org_id}\\valid\\labels'):
        os.makedirs(paths, exist_ok=True)

    # Первый вызов
    step_add = 0
    saved_photos = int(save_faces_from_video(path_to_video, member_id, 0, step_add, org_id))

    # Следующие вызовы
    while saved_photos < 100:
        step_add += 1
        saved_photos = save_faces_from_video(path_to_video, member_id, saved_photos, step_add, org_id)
        if saved_photos == 'Не хватает кадров':
            return 'Участник не добавлен. Попробуйте увеличить длину видео'
        else:
            saved_photos = int(saved_photos)

    #  Изменение .yaml файла, если он не существует - создание

    if not os.path.isfile(f'datasets\\dataset_{org_id}\\datasets.yaml'):
        data = {
            'train': '../train/images',
            'val': '../valid/images',
            'nc': 0,
            'names': []
        }
        with open(f'datasets\\dataset_{org_id}\\datasets.yaml', 'w', encoding='utf-8') as yaml_file:
            yaml.dump(data, yaml_file)

    with open(f'datasets\\dataset_{org_id}\\datasets.yaml', 'r', encoding='utf-8') as yaml_file:
        yaml_file_data = yaml.safe_load(yaml_file)
    yaml_file_data['names'].append(member_id)
    yaml_file_data['nc'] += 1

    with open(f'datasets\\dataset_{org_id}\\datasets.yaml', 'w', encoding='utf-8') as yaml_file:
        yaml.dump(yaml_file_data, yaml_file)

    return 'Участник добавлен в DataSet'


def save_faces_from_video(video_path, save_id, saved_photos, step_add, org_id, max_photos=100, confidence_threshold=0.8, img_size=(540, 540), train_prop=0.8):

    model_face_detection = YOLO('results for face detection\\weights\\best.pt')  # v8 nano, т.к. может работать in real time даже на процессоре
    model_face_detection.model.img_size = img_size

    # Открытие видео-файла с помощью OpenCV, получение количества кадров, расчёт сколько нужно фоток
    cap = cv2.VideoCapture(video_path)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    step = total_frames // max_photos

    if step_add == step:  # Если мы уже прошлись вообще по всему видео и не набрали достаточно кадров
        return 'Не хватает кадров'
    cap.set(cv2.CAP_PROP_POS_FRAMES, step_add)

    # Тут нужно сделать нормальное распределение на train и valid, чтобы не просто заполнялся dataset, а равномерно в train и valid. Каждое n_valid в valid
    need_make_for_valid = int(max_photos * (1 - train_prop) - (saved_photos * (1 - train_prop)))
    n_valid_count = max_photos // (max_photos * (1 - train_prop))  # Каждая n_valid_count должна быть добавлена
    if need_make_for_valid < 0:
        need_make_for_valid = 0

    # print('\n' * 20, need_make_for_valid, saved_photos)
    frame_index = 0

    while cap.isOpened():
        # Берём кадр из видео
        ret, frame = cap.read()
        if not ret:
            # Если кадр не был прочитан, выходим из цикла
            break
        if frame_index % step == 0:
            # Распознавание лиц на текущем кадре
            results = model_face_detection(frame)

            # Обработка результатов распознавания
            for result in results:
                # Получение координат ограничивающих прямоугольников (boxes) лиц
                boxes = result.boxes.xyxy.cpu().numpy()
                confidences = result.boxes.conf.cpu().numpy()

                for box, confidence in zip(boxes, confidences):
                    if confidence >= confidence_threshold:
                        # Извлечение координат ограничивающего прямоугольника
                        x1, y1, x2, y2 = map(int, box)
                        # Обрезание области с лицом из кадра
                        face_img = frame[y1:y2, x1:x2]
                        if need_make_for_valid and (saved_photos % n_valid_count) == 0:
                            directory_save = 'valid'
                            need_make_for_valid -= 1
                        else:
                            directory_save = 'train'

                        output_img_path = f'datasets\\dataset_{org_id}\\{directory_save}\\images\\{save_id}_{saved_photos}.jpg'
                        cv2.imwrite(output_img_path, face_img)
                        with open(f'datasets\\dataset_{org_id}\\{directory_save}\\labels\\{save_id}_{saved_photos}.txt', 'w', encoding='utf-8') as label:
                            label.write(f'{save_id} 0.5 0.5 1 1')

                        # Увеличение счетчика сохранённых фото
                        saved_photos += 1
                        # Проверка, достигнуто ли максимальное количество фотографий
                        if saved_photos >= max_photos:
                            cap.release()
        frame_index += 1

    return saved_photos


def check_already_in_dataset(org_id, path_to_video):
    path_to_model_face_classification = f'models\\model_{org_id}\\train\\weights\\best.pt'
    if not os.path.exists(path_to_model_face_classification):
        return 'Модель ещё не создана. Выберите соответствующий пункт в меню.'
    model_face_classification = YOLO(path_to_model_face_classification)
    model_face_classification.img_size = (640, 640)
    model_face_detection = YOLO('results for face detection\\weights\\best.pt')
    model_face_detection.model.img_size = (540, 540)
    cap = cv2.VideoCapture(path_to_video)
    frame_index = 0
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    step = total_frames // 10  # Т.к. нам нужно 10 фоток
    dct_cls_predictions = dict()  # Словарь из тех id, которые найдёт нейросеть классификации

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
        if frame_index % step == 0:
            results_detect = model_face_detection(frame)
            for result_detect in results_detect:
                boxes_detect = result_detect.boxes.xyxy.cpu().numpy()
                confidences_detect = result_detect.boxes.conf.cpu().numpy()
                for box, confidence in zip(boxes_detect, confidences_detect):
                    if confidence >= 0.8:
                        x1, y1, x2, y2 = map(int, box)
                        face = frame[y1:y2, x1:x2]
                        # Часть с классификацией
                        results_cls = model_face_classification(face)
                        for result_cls in results_cls:
                            cls_ids = result_cls.boxes.cls.cpu().numpy()
                            confidences_cls = result_cls.boxes.conf.cpu().numpy()
                            for cls_id, conf in zip(cls_ids, confidences_cls):
                                if conf >= 0.8:
                                    dct_cls_predictions[cls_id] = dct_cls_predictions.setdefault(cls_id, 0) + 1
        frame_index += 1

    detected_max = 0
    if dct_cls_predictions:
        for key in dct_cls_predictions:
            if dct_cls_predictions[key] > 2 and dct_cls_predictions[key] > detected_max:
                detected_max = dct_cls_predictions[key]
                detected_id = key

    if detected_max > 0:
        return f'Участник уже в DataSet, под id: {('000' + str(int(detected_id)))[-1:-5:-1][::-1]}'
    return 'Участник не в DataSet'


def remove_member_from_dataset(org_id, member_id):
    path_to_dir = f'datasets\\dataset_{org_id}'
    for dir_img in (f'\\train\\images\\{member_id}_', f'\\valid\\images\\{member_id}_'):
        path_to_dir += dir_img
        for i in range(100):
            path_to_file = path_to_dir + str(i) + '.jpg'
            if os.path.exists(path_to_file):
                os.remove(path_to_file)

    for dir_label in (f'\\train\\labels\\{member_id}_', f'\\valid\\labels\\{member_id}_'):
        path_to_dir += dir_label
        for i in range(100):
            path_to_file = path_to_dir + str(i) + '.txt'
            if os.path.exists(path_to_file):
                os.remove(path_to_file)

    with open(f'datasets\\dataset_{org_id}\\datasets.yaml', 'r', encoding='utf-8') as yaml_file:
        yaml_file_data = yaml.safe_load(yaml_file)
    yaml_file_data['names'].remove(member_id)
    yaml_file_data['nc'] -= 1

    with open(f'datasets\\dataset_{org_id}\\datasets.yaml', 'w', encoding='utf-8') as yaml_file:
        yaml.dump(yaml_file_data, yaml_file)

    return 'Участник удалён из DataSet'
