from ultralytics import YOLO, settings
import os


def start_learn(org_id):
    if not os.path.isdir(f'datasets\\dataset_{org_id}'):
        return 'Датасет не найден. Добавьте участников'

    model_path = f'models\\model_{org_id}'
    settings.update({'datasets_dir': '', 'download_dir': ''})

    if os.path.isdir(model_path):
        model = YOLO(f'models\\model_{org_id}\\train\\weights\\best.pt')
        model.train(data=f'datasets\\dataset_{org_id}\\datasets.yaml',
                    imgsz=640,
                    epochs=20,
                    batch=16,
                    save=True,
                    cache=True,
                    project=f'models\\model_{org_id}',
                    exist_ok=True,
                    mosaic=0,
                    cls=True,
                    degrees=15,
                    resume=True,
                    freeze=[0, 8]
                    )
        return 'Модель дообучена'
    else:
        os.makedirs(f'models\\model_{org_id}')
        model = YOLO('yolov8n')
        model.train(data=f'datasets\\dataset_{org_id}\\datasets.yaml',
                    imgsz=640,
                    epochs=20,
                    batch=16,
                    save=True,
                    cache=True,
                    project=f'models\\model_{org_id}',
                    exist_ok=True,
                    mosaic=0,
                    cls=True,
                    degrees=15,
                    )
        return 'Модель создана и обучена'
