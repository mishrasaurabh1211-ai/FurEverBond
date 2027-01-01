import argparse
import random
import time
import httpx


def simulate_collar(pet_id: str, base_url: str, interval_s: float, ticks: int):
    url = f"{base_url.rstrip('/')}/api/pets/{pet_id}/updates"
    print(f"Streaming synthetic collar telemetry for {pet_id} -> {url} ({ticks} ticks, every {interval_s}s)")

    with httpx.Client(timeout=10.0) as client:
        for i in range(1, ticks + 1):
            is_low_energy = (i == ticks)  # final tick simulates a tired/low-energy state
            walk_minutes = random.randint(0, 10) if is_low_energy else random.randint(25, 60)
            meal_completion = round(random.uniform(0.4, 0.6) if is_low_energy else random.uniform(0.8, 1.0), 2)
            rest_hours = round(random.uniform(5.0, 6.5) if is_low_energy else random.uniform(7.5, 9.5), 1)
            health_flag = "low_energy" if is_low_energy else "normal"
            steps = walk_minutes * random.randint(85, 110)

            payload = {
                "meal_completion": meal_completion,
                "walk_minutes": walk_minutes,
                "rest_hours": rest_hours,
                "medication_given": False,
                "health_flag": health_flag,
                "caregiver_note": f"[IoT Collar Tick {i}] {steps} steps recorded, rest={rest_hours}h.",
                "hours_since_last_update": 1.0,
            }
            resp = client.post(url, json=payload)
            resp.raise_for_status()
            data = resp.json()
            mood = data["avatar"]["avatar_mood_label"]
            state = data["new_state"]
            print(
                f"Tick {i}/{ticks} | steps={steps} | flag={health_flag} "
                f"-> avatar={mood} | state={state}"
            )
            if i < ticks:
                time.sleep(interval_s)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="FurEverBond IoT Collar Telemetry Simulator")
    parser.add_argument("--pet-id", default="PET-001")
    parser.add_argument("--url", default="http://127.0.0.1:8000")
    parser.add_argument("--interval", type=float, default=2.0)
    parser.add_argument("--ticks", type=int, default=4)
    args = parser.parse_args()
    simulate_collar(args.pet_id, args.url, args.interval, args.ticks)
