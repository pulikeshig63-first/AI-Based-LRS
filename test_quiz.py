
import requests

url = "http://127.0.0.1:5000/api/quiz-result"

data = {
    "student_id": "student001",
    "subject": "Python",
    "topic": "Loops",
    "score": 90
}

response = requests.post(url, json=data)

print("Status Code:", response.status_code)
print("Response:")
print(response.json())
