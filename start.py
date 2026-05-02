import subprocess
import time

services = [
    ("user-service", "python3 user-service/app.py"),
    ("album-service", "python3 album-service/app.py"),
    ("review-service", "python3 review-service/app.py"),
    ("api-gateway", "python3 api-gateway/gateway.py"),
]

processes = []

print("Запуск микросервисов...")
for name, command in services:
    print(f"Запуск {name}...")
    process = subprocess.Popen(command, shell=True)
    processes.append(process)
    time.sleep(2)


try:
    for process in processes:
        process.wait()
except KeyboardInterrupt:
    for process in processes:
        process.terminate()