from ultralytics import YOLO
import yaml
import cv2
import os


# Это для видео
def save_faces_from_video(video_path, save_id, saved_photos, step_add, class_index, max_photos=100, confidence_threshold=0.8, img_size=(540, 540)):

    project_path = '\\'.join(os.path.realpath(__file__).split('\\')[:-2]) + '\\'

    model_face_detection = YOLO(project_path + 'runs/detect/results for face detection/weights/best.pt')  # v8 nano, т.к. может работать in real time даже на процессоре
    model_face_detection.model.img_size = img_size

    # Открытие видеофайла с помощью OpenCV, получение количества кадров, рассчёт сколько нужно фоток
    cap = cv2.VideoCapture(video_path)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    cap.set(cv2.CAP_PROP_POS_FRAMES, step_add)
    step = total_frames // max_photos

    list(map(lambda name: os.makedirs(f'{name}/', exist_ok=True), (project_path + 'datasets/train/images', project_path + 'datasets/train/labels', project_path + 'datasets/valid/images', project_path + 'datasets/valid/labels')))

    if step_add == step:  # Если мы уже прошлись вообще по всему видео и не набрали достаточно кадров
        return 'Не хватает кадров'

    # Тут нужно сделать нормальное распределение на train и valid, чтобы не просто заполнялся dataset, а равномерно в train и valid. Например, каждое 5ое в valid
    need_make_for_train = int(max_photos * 0.8) - saved_photos
    if need_make_for_train < 0:
        need_make_for_train = 0

    print('\n'*20, need_make_for_train, saved_photos)
    frame_index = 0

    while cap.isOpened():
        # Чтение кадра из видео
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
                boxes = result.boxes.xyxy.cpu().numpy()  # можно добавить .cpu().numpy()
                confidences = result.boxes.conf.cpu().numpy()  # можно добавить .cpu().numpy()

                for box, confidence in zip(boxes, confidences):
                    if confidence >= confidence_threshold:
                        # Извлечение координат ограничивающего прямоугольника
                        x1, y1, x2, y2 = map(int, box)
                        # Обрезание области с лицом из кадра
                        face = frame[y1:y2, x1:x2]
                        if need_make_for_train:
                            directoria_save = 'train'
                            need_make_for_train -= 1
                        else:
                            directoria_save = 'valid'

                        output_path = project_path + f'datasets/{directoria_save}/images/{save_id}_{saved_photos}.jpg'
                        cv2.imwrite(output_path, face)
                        with open(project_path + f'datasets/{directoria_save}/labels/{save_id}_{saved_photos}.txt', 'w', encoding='utf-8') as label:
                            label.write(f'{class_index} 0.5 0.5 1 1')

                        # Увеличение счетчика кадров для уникальных имен файлов
                        saved_photos += 1
                        # Проверка, достигнуто ли максимальное количество фотографий
                        if saved_photos >= max_photos:
                            cap.release()
        frame_index += 1

    return saved_photos


def start(video_path, id_add, max_photos=250):
    step_add = 0
    class_index = int(id_add)

    # Первый вызов
    saved_photos = int(save_faces_from_video(video_path, id_add, 0, step_add, class_index))

    # Следующие вызовы
    while saved_photos < max_photos:
        step_add += 1
        saved_photos = save_faces_from_video(video_path, id_add, saved_photos, step_add, class_index)
        if saved_photos != 'Не хватает кадров':
            saved_photos = int(saved_photos)
        else:
            break

    with open('\\'.join(os.path.realpath(__file__).split('\\')[:-2]) + '\\datasets\\datasets.yaml', 'r', encoding='utf-8') as yaml_file:
        yaml_file_data = yaml.safe_load(yaml_file)

    if id_add not in yaml_file_data['names']:
        yaml_file_data['names'].append(id_add)
        yaml_file_data['nc'] += 1

    with open('\\'.join(os.path.realpath(__file__).split('\\')[:-2]) + '\\datasets\\datasets.yaml', 'w', encoding='utf-8') as yaml_file:
        yaml.dump(yaml_file_data, yaml_file)

    # После изменения параметров .yaml фалйа, мы дообучаем нейронку на новых данных


start('C:\\Users\\Moroz\\Desktop\\face control\\add\\video nastya.mp4', '0002')
