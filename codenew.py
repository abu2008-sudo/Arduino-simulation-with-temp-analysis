from datetime import datetime
import csv 
import random
import time
class DataRecord:
    def __init__(self,temp,humidity,timestamp):
        self.temp = temp
        self.humidity = humidity
        self.timestamp = timestamp

    def __repr__(self):              ## not understood yet, doubt to be cleared 
        return f"{self.timestamp.strftime('%Y-%m-%d %H:%M:%S')} | Temp: {self.temp} | Humidity: {self.humidity}"
            

class CSVLogger:   
    def __init__(self,datalist,filename = "sensor.csv"):
        self.datalist = datalist
        self.filename = filename

    def save_to_csv(self,write_header = False):
        try:
            file_exists = False
            try:
                with open(self.filename,"r"):
                    file_exists = True
            except FileNotFoundError:
                file_exists = False

            write_header = write_header or not file_exists            
            with open(self.filename, "a", newline="") as file:
                writer = csv.writer(file) 
                if write_header:
                    writer.writerow(["Temp","Humidity","Time"])

                for d in self.datalist:
                    writer.writerow([d.temp, d.humidity, d.timestamp])

            print(f"Data saved to {self.filename}")   
        except Exception as e:
            print(f"Error saving to CSV: {e}")



class DataManager:
    
    def __init__(self,logger):
        self.datalist =[] 
        self.logger = logger 


    def collect_data(self,n):
        for _ in range(n):
            temp = round(random.uniform(27,32),2) 
            humidity = round(random.uniform(30,52),2)  
            timestamp = datetime.now()

            record = DataRecord(temp ,humidity ,timestamp)
            self.datalist.append(record)
            self.logger.save_to_csv(write_header=False)

            # Optional: see in console
            print(f"Collected: {record}")

            
            time.sleep(1)

    def search_time_range(self,start,end):
       return [d for d in self.datalist if start <= d.timestamp <= end]     


class Menu:
    def __init__(self):
        self.manager = DataManager(logger=None)
        self.logger = CSVLogger(self.manager.datalist)
        self.manager.logger = self.logger 

    def run(self):
        print("Collecting initial data...")
        self.manager.collect_data(5)  # initial dataset

        while True:
            print("\n--- Time Range Search ---")

            start = datetime.strptime(
                input("Start (YYYY-MM-DD HH:MM:SS): "),
                "%Y-%m-%d %H:%M:%S"
            )
            end = datetime.strptime(
                input("End (YYYY-MM-DD HH:MM:SS): "),
                "%Y-%m-%d %H:%M:%S"
            )

            results = self.manager.search_time_range(start, end)

            if results:
                for r in results:
                    print(r)
            else:
                print("No records found.")

            print("\n1. Search again")
            print("2. Exit")

            if input("Choice: ") == "2":
                print("Exiting program.")
                break