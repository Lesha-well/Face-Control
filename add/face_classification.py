from ultralytics import YOLO
import os


def prediction(path_or_frames, what):
    project_path = '\\'.join(os.path.realpath(__file__).split('\\')[:-2]) + '\\'
    model_classification = YOLO(project_path + 'runs\\detect\\results for classification\\results for classification\\weights\\best.pt')
    model_classification.model.img_size = (640, 640)
    if what == 'path':
        image_files = os.listdir(path_or_frames)
        for image_file in image_files:
            image_path = path_or_frames + '\\' + image_file
            results = model_classification(image_path)
            for result in results:
                classes = result.boxes.cls.cpu().numpy()
                for class_id, conf in zip(classes, result.boxes.conf):
                    if conf >= 0.99:  # Тут мы проверяем, насколько нейронка уверена в том, что это лицо кого-то из тех, на ком она обучалась
                        for im in image_files:
                            os.remove(path_or_frames + '\\' + im)
                        print(conf)
                        return class_id
        return 'no'

    else:
        print('frames')
