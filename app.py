from afet_yonetim.earthquakes import fetch_and_save_data
from afet_yonetim.turkey_risks import log_turkey_risks_final_v3

def main():
    print("Deprem takip sistemi başladı...")
    fetch_and_save_data()
    log_turkey_risks_final_v3()

if __name__ == "__main__":
    main()
