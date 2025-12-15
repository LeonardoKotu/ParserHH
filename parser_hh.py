import requests
import json
from datetime import datetime
import time

def get_vacancy_details(vacancy_id):
    """Получает детальную информацию о вакансии"""
    try:
        response = requests.get(f'https://api.hh.ru/vacancies/{vacancy_id}')
        if response.status_code == 200:
            return response.json()
    except Exception as e:
        print(f"Error getting details for vacancy {vacancy_id}: {e}")
    return None

def enhanced_parser():
    roles = [
        "Data Scientist",
        "Data Engineer",
        "Big Data",
        "Machine Learning"
    ]

    areas = {
        "Москва": 1,
        "Санкт-Петербург": 2,
        "Новосибирск": 4,
        "Екатеринбург": 3,
        "Краснодар": 53
    }

    all_vacancies = []
    load_time = datetime.now().isoformat()

    for role in roles:
        for city, area_id in areas.items():
            print(f"Сбор вакансий: {role} в {city}")

            params = {
                'text': role,
                'area': area_id,
                'per_page': 100,
                'page': 0
            }

            response = requests.get('https://api.hh.ru/vacancies', params=params)
            data = response.json()

            for vacancy in data['items']:
                # Получаем детальную информацию
                details = get_vacancy_details(vacancy['id'])
                time.sleep(0.1)  # Задержка чтобы не заблокировали
                
                all_vacancies.append({
                    "vacancy_id": vacancy['id'],
                    "title": vacancy['name'],
                    "company": vacancy['employer']['name'],
                    "city": city,
                    "role": role,
                    "salary": vacancy.get('salary'),
                    "description": details.get('description') if details else None,
                    "experience": vacancy.get('experience', {}).get('name'),
                    "employment": vacancy.get('employment', {}).get('name'),
                    "source": "hh",
                    "load_timestamp": load_time
                })

    # Сохраняем в JSON
    with open("vacancies_raw.json", "w", encoding="utf-8") as f:
        json.dump(all_vacancies, f, ensure_ascii=False, indent=2)

    print(f"Сохранено вакансий: {len(all_vacancies)}")
    return all_vacancies