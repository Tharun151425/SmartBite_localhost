import requests
from datetime import datetime

def todays_date():
    return datetime.today().strftime("%Y-%m-%d")

def steps_covered(access_token):
    if not access_token:
        return None
    header = {'Authorization': f'Bearer {access_token}'}
    try:
        response = requests.get(
            f'https://api.fitbit.com/1/user/-/activities/date/{todays_date()}.json',
            headers=header
        ).json()
        return response.get('summary', {}).get('steps')
    except:
        return None

def dist_covered(access_token):
    if not access_token:
        return None
    header = {'Authorization': f'Bearer {access_token}'}
    try:
        response = requests.get(
            f'https://api.fitbit.com/1/user/-/activities/date/{todays_date()}.json',
            headers=header
        ).json()
        return response.get('summary', {}).get('distances', [{}])[0].get('distance')
    except:
        return None

def cal_burned(access_token):
    if not access_token:
        return None
    header = {'Authorization': f'Bearer {access_token}'}
    try:
        response = requests.get(
            f'https://api.fitbit.com/1/user/-/activities/date/{todays_date()}.json',
            headers=header
        ).json()
        return response.get('summary', {}).get('caloriesOut')
    except:
        return None