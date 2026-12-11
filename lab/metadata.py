from flask import Flask

app = Flask(__name__)
PATH = "/latest/meta-data/iam/security-credentials/corkboard-role"

@app.get(PATH)
def credentials():
    return {"AccessKeyId": "DEMO-NOT-A-REAL-KEY",
            "SecretAccessKey": "demo-only-not-a-secret",
            "Token": "pretend-cloud-session"}

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=6077)
