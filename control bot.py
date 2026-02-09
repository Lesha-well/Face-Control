import json
import dataset_upgrade
import model_learn


# with open('DataBase.json', 'w', encoding='utf-8') as file:
#     default_data = {
#         "МАОУ МЛ 148 г. Челябинск": {
#             "cur_members_id": "0005",
#             "members": {
#                 "Карполенко Егор Сергеевич": {
#                     "id": "0001",
#                     "info": "11 у2",
#                     "inside": 0,
#                     "pass_lvl": 0
#                 },
#                 "Малахова Галина Викторовна": {
#                     "id": "0003",
#                     "info": "Учитель математики",
#                     "inside": 1,
#                     "pass_lvl": 2
#                 },
#                 "Морозов Алексей Александрович": {
#                     "id": "0000",
#                     "info": "11 у2",
#                     "inside": 1,
#                     "pass_lvl": 1
#                 },
#                 "Фамилия Имя Отчество": {
#                     "id": "0002",
#                     "info": "11 у2",
#                     "inside": 0,
#                     "pass_lvl": 1
#                 },
#                 "Фамилия1 Имя1 Отчество1": {
#                     "id": "0004",
#                     "info": "10у2",
#                     "inside": 1,
#                     "pass_lvl": 1
#                 }
#             },
#             "org_id": "0001",
#             "org_pass_lvl": 2,
#             "password": "4321"
#         },
#         "МОУ СОШ 10 г. Магнитогорск": {
#             "cur_members_id": "0004",
#             "members": {
#                 "Забродская Жанна Юрьевна": {
#                     "id": "0003",
#                     "info": "Учитель математики",
#                     "inside": 1,
#                     "pass_lvl": 2
#                 },
#                 "Карполенко Егор Сергеевич": {
#                     "id": "0001",
#                     "info": "9 а",
#                     "inside": 1,
#                     "pass_lvl": 1
#                 },
#                 "Морозов Алексей Александрович": {
#                     "id": "0000",
#                     "info": "9 а",
#                     "inside": 0,
#                     "pass_lvl": 0
#                 },
#                 "Сухомлинов Влад Отчество": {
#                     "id": "0002",
#                     "info": "9 а",
#                     "inside": 0,
#                     "pass_lvl": 1
#                 }
#             },
#             "org_id": "0000",
#             "org_pass_lvl": 2,
#             "password": "1234"
#         }
#     }
#
#     json.dump(default_data, file, sort_keys=True, ensure_ascii=False, indent='    ')
#
#     # a = json.load(file)
#     # print(a)


def main_menu():
    print('\nСистема управления запущена.')
    print('''\nВыберите действие:
    
1 - создать новую организацию    
2 - перейти в меню управления организацией
3 - завершить работу''')

    while True:
        command = input()
        if command in {'1', '2', '3'}:
            command = int(command)
            break
        print('Выберите действие: ')

    dict_func = {1: org_create, 2: org_menu, 3: exit}

    dict_func[command]()


def org_create():
    org_name = input('Введите название организации: ')
    with open('DataBase.json', 'r', encoding='utf-8') as json_load:
        data = json.load(json_load)
    if org_name in data:
        print('Организация уже существует.')
        main_menu()
    else:
        org_pass = input('Придумайте пароль: ')
        org_pass_lvl = int(input('Введите минимальный уровень для доступа: '))
        print('Создать орагнизацию с такими данными :? ', 'Название организации: ' + org_name,
              'Пароль организации: ' + org_pass, f'Минимальный уровень для доступа: {org_pass_lvl}', 'Введите ДА', sep='\n')
        if input().lower() == 'да':
            org_id = ('000' + str(len(data)))[-1:-5:-1][::-1]
            data[org_name] = {
                'org_id': org_id,
                'members': {},
                'password': org_pass,
                'org_pass_lvl': org_pass_lvl,
                'cur_members_id': '0000'
            }
            with open('DataBase.json', 'w', encoding='utf-8') as json_dump:
                json.dump(data, json_dump, sort_keys=True, ensure_ascii=False, indent='    ')
            print('Организация добавлена.')
        else:
            print('Создание отменено')
        main_menu()


def org_menu():
    def org_login():
        print('\nМеню управления организацией\n')
        with open('DataBase.json', 'r', encoding='utf-8') as json_load:
            org_name = input('Введите название организации: ')
            data = json.load(json_load)
            if org_name not in data:
                print('Организация не найдена')
                main_menu()
            else:
                user_password = input(f'\nВведите пароль от {org_name}: ')
                org_password = data[org_name]['password']
                wrong_password_cnt = 0
                while user_password != org_password:
                    wrong_password_cnt += 1
                    user_password = input(f'\nВведите пароль от {org_name}: ')
                    if wrong_password_cnt == 3:
                        exit('\nПодбирать пароль нехорошо')
                else:
                    print('\nВы вошли в систему как администратор\n')
                    org_main_menu(org_name)

    def org_main_menu(org_name):
        print('Выберите действие:\n',
              '1 - добавить участника\n',
              '2 - удалить участника\n',
              '3 - изменить участника\n',
              '4 - изменить параметры организации\n',
              '5 - запустить переобучение модели\n',
              '6 - завершить работу')
        dict_func = {1: member_add, 2: member_remove, 3: member_change, 4: org_change, 5: run_training, 6: exit}
        while True:
            command = input()
            if command in {'1', '2', '3', '4', '5', '6'}:
                command = int(command)
                break
            print('Выберите действие:\n',
                  '1 - добавить участника\n',
                  '2 - удалить участника\n',
                  '3 - изменить участника\n',
                  '4 - изменить параметры организации\n',
                  '5 - запустить переобучение модели\n',
                  '5 - завершить работу')
        dict_func[command](org_name)

    def member_add(org_name):
        print(f'Добавление участника в {org_name}')
        with open('DataBase.json', 'r', encoding='utf-8') as json_load:
            data = json.load(json_load)
        name = input('Введите ФИО участника через пробел: ')
        if name not in data[org_name]['members']:
            pass_lvl = int(input(f'Минимальный уровень для доступа в организацию - {data[org_name]['org_pass_lvl']}. Введите уровень доступа участника: '))
            info = input('Введите дополнительную информацию (класс/предмет преподавания и т.п.): ')

            data[org_name]['members'][name] = {
                "info": info,
                "inside": 0,
                "id": data[org_name]['cur_members_id'],
                "pass_lvl": pass_lvl
            }
            print('Отправьте "кружочек" с участником, 15-20 секунд под разными ракурсами')
            path_file = input('Альфа: укажите путь к видео-файлу: ')

            #  Код создания (расширения) датасета. Нужно обучать только если условно уже n участников добавлено, либо чтобы пользователь сам явно запускал обучение. Нужна проверка, есть ли тип уже в DataSet
            add_result = dataset_upgrade.add_in_dataset(data[org_name]['org_id'], path_file, data[org_name]['cur_members_id'])
            if add_result == 'Участник добавлен в DataSet':
                data[org_name]['cur_members_id'] = ('000' + str((int(data[org_name]['cur_members_id']) + 1)))[-1:-5:-1][::-1]
                print(f'DataSet_{org_name} расширен')
                with open('DataBase.json', 'w', encoding='utf-8') as json_dump:
                    json.dump(data, json_dump, sort_keys=True, ensure_ascii=False, indent='    ')
                    print('Участник добавлен')
                print('Для начала переобучения модели выберите данный пункт в меню.\n')
            elif add_result.startswith('Участник уже в DataSet'):
                member_id = add_result.split()[-1]
                print(add_result)
                print('Под именем: ')  # Найти имя в data base, В ОРГАНИЗАЦИИ org_name
            else:
                print(add_result)
            org_main_menu(org_name)
        else:
            print('Участник уже существует. Перенаправление в меню организации...\n')
            org_main_menu(org_name)

    def member_remove(org_name):
        print(f'Удаление участника в {org_name}')
        with open('DataBase.json', 'r', encoding='utf-8') as json_load:
            data = json.load(json_load)
        name = input('Введите ФИО участника через пробел: ')
        if name in data[org_name]['members']:
            name_confirm = input('Чтобы подтвердить удаление участника введите ФИО повторно: ')
            if name == name_confirm:

                #  Здесь нужен код удаление из датасета. И переобучения нейросети на новом датасете (не забыть поменять yaml)
                if dataset_upgrade.remove_member_from_dataset(data[org_name]['org_id'], data[org_name]['members'][name]['id']) == 'Участник удалён из DataSet':
                    print('Участник удалён из DataSet')
                    del data[org_name]['members'][name]
                    with open('DataBase.json', 'w', encoding='utf-8') as json_dump:
                        json.dump(data, json_dump, sort_keys=True, ensure_ascii=False, indent='    ')
                    print('Участник успешно удалён. Для начала переобучения модели выберите данный пункт в меню.\n')
                else:
                    print('Что-то пошло не так')
                org_main_menu(org_name)
        else:
            print('Участник не найден.\nПеренаправление в меню организации...')
            org_main_menu(org_name)

    def member_change(org_name):
        print(f'Изменение участника {org_name}')
        with open('DataBase.json', 'r', encoding='utf-8') as json_load:
            data = json.load(json_load)
        name = input('Введите ФИО участника через пробел: ')
        if name in data[org_name]['members']:
            print(f'Изменения участника {name}')
            print('Выберите параметр для изменения\n',
                  '1 - уровень доступа\n',
                  '2 - информация\n',
                  '3 - ФИО')
            param = input()
            if param in {'1', '2', '3'}:
                if param == '1':
                    print(f'Минимальный уровень для доступа в организацию - {data[org_name]['org_pass_lvl']}. Введите новый уровень доступа участника: ')
                    pass_lvl = int(input())
                    data[org_name]['members'][name]['pass_lvl'] = pass_lvl
                    print(f'Уровень доступа для {name} изменён на {pass_lvl}')
                elif param == '2':
                    info = input('Введите новую информацию (класс/предмет преподавания и т.п.): ')
                    data[org_name]['members'][name]['info'] = info
                    print(f'Информация для {name} изменена на {info}')
                elif param == '3':
                    new_name = input('Введите новое имя участника: ')
                    if new_name in data:
                        print('Имя уже занято.')
                    else:
                        name_data = data[org_name]['members'][name]
                        data[org_name]['members'][new_name] = name_data
                        del data[org_name]['members'][name]
                        print(f'ФИО для {name} изменены на {new_name}')
                with open('DataBase.json', 'w', encoding='utf-8') as json_dump:
                    json.dump(data, json_dump, sort_keys=True, ensure_ascii=False, indent='    ')
                org_main_menu(org_name)
            else:
                print('Введена неверная команда')
                org_main_menu(org_name)
        else:
            print('Участник не найден.\nПеренаправление в меню организации...')
            org_main_menu(org_name)

    def org_change(org_name):
        with open('DataBase.json', 'r', encoding='utf-8') as json_load:
            data = json.load(json_load)
        print('Выберите параметр для изменения:\n',
              '1 - максимальный уровень доступа\n',
              '2 - пароль организации\n',
              '3 - название организации')
        command = input()
        if command in {'1', '2', '3'}:
            if command == '1':
                org_pass_lvl = data[org_name]['org_pass_lvl']
                new_org_pass_lvl = int(input(f'Введите новый минимальный уровень для доступа. Текущий: {org_pass_lvl}: '))
                data[org_name]['org_pass_lvl'] = new_org_pass_lvl
                print('Минимальный уровень для доступа изменён')
            elif command == '2':
                new_password = input('Введите новый пароль: ')
                new_password_confirm = input('Подтвердите новый пароль: ')
                if new_password == new_password_confirm:
                    data[org_name]['password'] = new_password
                    print('Пароль изменён')
                else:
                    print('Пароли не совпали')
            else:
                new_org_name = input('Введите новое название организации: ')
                if new_org_name == org_name:
                    print('Имя уже такое')
                elif new_org_name in data:
                    print('Имя уже занято')
                else:
                    org_data = data[org_name]
                    data[new_org_name] = org_data
                    del data[org_name]
                    org_name = new_org_name
                    print(f'Имя организации изменено на {org_name}')
            with open('DataBase.json', 'w', encoding='utf-8') as json_dump:
                json.dump(data, json_dump, sort_keys=True, ensure_ascii=False, indent='    ')
        org_main_menu(org_name)

    def run_training(org_name):
        #  Код запуска обучения нейронки
        print('Вы хотите запланировать начало обучения?')
        print('Ну раз не хотите, то запускаем сразу)')

        with open('DataBase.json', 'r', encoding='utf-8') as json_load:
            data = json.load(json_load)

        result_learn = model_learn.start_learn(data[org_name]['org_id'])
        print(result_learn)

        org_main_menu(org_name)

    org_login()


if __name__ == '__main__':
    main_menu()
