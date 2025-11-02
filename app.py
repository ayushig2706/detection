# app.py
from src.inference import predict_comment

if __name__ == "__main__":
    print("🔥 Real-Time Obfuscated Abusive Comment Detector 🔥\n")
    while True:
        comment = input("Enter comment (or 'exit' to quit): ")
        if comment.lower() == "exit":
            break
        result = predict_comment(comment)
        print(f"Prediction: {result}\n")
