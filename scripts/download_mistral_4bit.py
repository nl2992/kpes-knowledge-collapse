import time
from huggingface_hub import snapshot_download
for i in range(30):
    try:
        print(snapshot_download('unsloth/mistral-7b-instruct-v0.3-bnb-4bit'), flush=True); break
    except Exception as e:
        print('retry', i, type(e).__name__, flush=True); time.sleep(5)
