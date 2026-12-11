import time
import psutil
import tkinter as tk
from tkinter import messagebox
import threading
import traceback
from datetime import datetime

# Settings
TARGET_PERCENT = 95
LOW_BATTERY_PERCENT = 20
CHECK_INTERVAL = 60
REPEAT_ALARM = True

def log(message):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] {message}", flush=True)

def show_popup(title, message):
    try:
        log(f"Preparing popup: {title}")

        def popup():
            try:
                root = tk.Tk()
                root.withdraw()

                root.attributes("-topmost", True)
                root.lift()
                root.focus_force()

                messagebox.showwarning(
                    title,
                    message,
                    parent=root
                )

                log(f"Popup closed: {title}")
                root.destroy()

            except Exception as e:
                log(f"ERROR inside popup: {e}")
                traceback.print_exc()

        threading.Thread(target=popup, daemon=True).start()

    except Exception as e:
        log(f"ERROR while triggering popup: {e}")
        traceback.print_exc()

def monitor_battery():
    full_alerted = False
    low_alerted = False

    log("======================================")
    log("       BATTERY ALARM APPLICATION")
    log("======================================")

    log(f"Full battery threshold: {TARGET_PERCENT}%")
    log(f"Low battery threshold: {LOW_BATTERY_PERCENT}%")
    log(f"Check interval: {CHECK_INTERVAL} seconds")
    log(f"Repeat alarm: {REPEAT_ALARM}")

    while True:
        try:
            log("Checking battery status...")

            battery = psutil.sensors_battery()

            if battery is not None:
                percent = battery.percent
                plugged_in = battery.power_plugged

                log(f"Battery percentage: {percent}%")
                log(f"Charger connected: {plugged_in}")

                # ==================================
                # LOW BATTERY ALERT
                # Only when charger is disconnected
                # ==================================

                if not plugged_in and percent < LOW_BATTERY_PERCENT:

                    log("LOW BATTERY DETECTED! Charger disconnected.")

                    if not low_alerted or REPEAT_ALARM:
                        show_popup(
                            "Low Battery Warning!",
                            f"Your battery is at {percent:.0f}%.\n\n"
                            "Your battery is running low!\n"
                            "Please connect your charger."
                        )

                        low_alerted = True
                        log("Low battery popup triggered.")

                else:
                    if low_alerted:
                        log("Low battery alert reset.")

                    low_alerted = False

                # ==================================
                # FULL BATTERY ALERT
                # Only when charger is connected
                # ==================================

                if plugged_in and percent >= TARGET_PERCENT:

                    log("TARGET BATTERY LEVEL REACHED! Charger connected.")

                    if not full_alerted or REPEAT_ALARM:
                        show_popup(
                            "Battery Charged!",
                            f"Your battery is at {percent:.0f}%.\n\n"
                            "Please unplug your charger."
                        )

                        full_alerted = True
                        log("Full battery popup triggered.")

                else:
                    if full_alerted:
                        log("Full battery alert reset.")

                    full_alerted = False

            else:
                log("WARNING: Battery information unavailable.")

        except Exception as e:
            log(f"ERROR during battery monitoring: {e}")
            traceback.print_exc()

        log(f"Waiting {CHECK_INTERVAL} seconds...")
        time.sleep(CHECK_INTERVAL)

if __name__ == "__main__":
    try:
        monitor_battery()

    except KeyboardInterrupt:
        log("Application stopped manually by user.")

    except Exception as e:
        log(f"FATAL ERROR: {e}")
        traceback.print_exc()

    finally:
        log("Battery alarm application stopped.")
