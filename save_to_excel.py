from retrieve import get_activities_by_time, get_access_token
from refresh_tokens import refresh_tokens, save_tokens_to_env
from datetime import datetime
import sys
from methods import convert_distance_to_km, convert_moving_time_to_hms, average_speed_min_per_km, maxspeed_miles_to_km, get_file_path
import pandas as pd
import calendar
import os

#Save_to_excel.py
#Author: Juho Tepponen, Github: Jupesate
#Version: 15.7.2025
#Tällä haetaan itse aktiviteetit exceliin, tämä hyödyntää muita python tiedostoja.
#


## Tällä voidaan hakea viimeisin aktiviteetti exceliin, jos halutaan tutkailla
#Enemmän debuggaamista varten vain
def save_to_excel(activity, athlete_info):
    # Create a DataFrame for the activity
    activity_data = {
        'Name': [activity['name']],
        'Distance (km)': [convert_distance_to_km(activity['distance'])],
        'Moving Time (h:min)': [convert_moving_time_to_hms(activity['moving_time'])],
        'Moving Time (seconds)': [activity['moving_time']],
        'Elapsed Time (s)': [activity['elapsed_time']], ##Sinänsä turha tässä vian näkyy tauot + reeni. 
        'Type': [activity['type']],
        'Start Date': [activity['start_date_local']],
        'Average Speed (min/km)': [average_speed_min_per_km(convert_distance_to_km(activity['distance']),activity['moving_time'])],
        'Max Speed (m/s)': [maxspeed_miles_to_km(activity['max_speed'])]
    }
    
    activity_df = pd.DataFrame(activity_data)
    
    # Create a DataFrame for the athlete info
    athlete_data = {
        'Athlete Name': [f"{athlete_info['firstname']} {athlete_info['lastname']}"],
        'Athlete ID': [athlete_info['id']],
        'City': [athlete_info.get('city', '')],
        'Country': [athlete_info.get('country', '')]
    }
    athlete_df = pd.DataFrame(athlete_data)
    # Save both DataFrames to an Excel file
    with pd.ExcelWriter('strava_activity.xlsx') as writer:
        activity_df.to_excel(writer, sheet_name='Activity', index=False)
        athlete_df.to_excel(writer, sheet_name='Athlete Info', index=False)
        

#Tämä on se mitä käytän päivittäin, jokaisen juoksun jälkeen jos haluan katsella Power Bi:tä
#activities     === json muodossa oleva tiedosto, joka sisältää kuukauden aktiviteetit
#file_path      === tiedostopolku mihin halutaan tiedot tallentaa
#kuukauden_nimi === minkä kuukauden tiedot tallennetaan
def save_multiple_activities_to_excel(activities, file_path, kuukauden_nimi):
    # Placeholder implementation to avoid syntax error
    all_activities_data = []
    for activity in activities:
        activity_data = {
        'Name': activity['name'],
        'Distance (km)': convert_distance_to_km(activity['distance']),
        'Moving Time (h:min)': (activity['moving_time']),#Ei muuteta, koska ei järkeä
        'Type': activity['type'],
        'Start Date': activity['start_date_local'].replace('Z', ''),
        'Average Speed (min/km)': average_speed_min_per_km(convert_distance_to_km(activity['distance']),activity['moving_time']),
        'Average Speed (m/s)': activity['average_speed'],
    }
        if(activity['has_heartrate']):
            activity_data['Average Heart rate (b/min)'] = activity['average_heartrate']

        all_activities_data.append(activity_data)
    all_activity_df = pd.DataFrame(all_activities_data)
    os.makedirs(file_path,exist_ok=True)     
    with pd.ExcelWriter(f"{file_path}/Aktiviteetit_{kuukauden_nimi}.xlsx") as writer:
        all_activity_df.to_excel(writer, sheet_name='activities', index=False)
    print("Succesful printing")

def change_last_month(year):
    after = f"1/12/{year}" 
    before = f"{1}/1/{year + 1}"
    return after, before

def change_time(month, year):
    after = f"1/{month}/{year}" 
    before = f"{1}/{month + 1}/{year}"
    return after, before

##Tätä käytetään kun halutaan tietyn kuukauden aika.
## int year  === 2022, mikä vuosi
## int month === 7, mikä kuukausi
## string access_token
def get_months_activity(access_token, month, year):
    #Ensin pitää saada muutettua kuukausi muotoon "01/06/2025"
    #Eli pitää osata etsiä netistä tai jollain importilla 
    #Monta päivää kuukaudessa on ollut tiettynä vuotena.
    #number_of_days = calendar.monthrange(year,month)[1] ##Palauttaa viimeisen päivän nimen ja toisena numeron
    #print(number_of_days)
    
    if(month == 12):
        after, before = change_last_month(year)
    else:
        after, before = change_time(month, year)
    
    #after = f"1/{month}/{year}" 
    #before = f"{1}/{seuraava_kk}/{year}"
    activities = get_activities_by_time(access_token, before, after)
    file_path, kuukauden_nimi = get_file_path(month, year)
    save_multiple_activities_to_excel(activities, file_path, kuukauden_nimi)
    #print(after + " " + before)
    
        
##Ohjelman ajamiseen main
if __name__ == "__main__":
    #before = "1/7/2025"
    #after = "1/6/2025"

    if(len(sys.argv) == 1):
        now = datetime.now()
        month = now.month
        year = now.year
    elif(len(sys.argv) == 3):
        try:
            month = int(sys.argv[1])
            year = int(sys.argv[2])
        except Exception as e:
            print("Vääränlainen syöte, käytä: python save_to_excel.py <month> <year>")
            sys.exit(1)
    else:
        print("Vääränlainen syöte, käytä: python save_to_excel.py <month> <year>")
        sys.exit(1)

    if(month <= 0 or month > 12):
            print(f"Annoitte viallisen kuukauden {month} annathan kuukauden välillä 1-12")
            sys.exit(1)
    if(year <= 2020 or year > 2030):
            print(f"Annoitte viallisen vuoden {year} eli liian iso tai pieni")
            sys.exit(1)

    #while True:
    #    month = int(input("Give month number of the month you wish to get activities (e.g 1,2,3...12)\n > "))
    #    if(month <= 0 or month > 12):
    #        print(f"Annoitte viallisen kuukauden {month}")
    #        continue
    #    break
    #    
    #year = int(input("Give the months year (e.g 2023,2024...2042)\n >"))

    try:
        access, refresh = refresh_tokens()
        #print("access token: " + access + " ja \n refresh token: " + refresh)
        save_tokens_to_env(access, refresh)
    except Exception as e:
        print(e)

    try:
        access_token = get_access_token()
        print("Access token retrieved successfully.")
        print(f"Access Token: {access_token}")
        get_months_activity(access_token, month, year)
        #athlete_info = get_athlete_info(access_token)
        #latest_activity = get_latest_activity(access_token)
        #save_to_excel(latest_activity, athlete_info)
        print("Data saved successfully.")
    except Exception as e:
        print(e)
    