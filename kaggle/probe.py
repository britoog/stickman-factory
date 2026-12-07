import subprocess, urllib.request
print(subprocess.run(["nvidia-smi"], capture_output=True, text=True).stdout)
try:
    print("HF", urllib.request.urlopen("https://huggingface.co", timeout=20).status)
except Exception as e:
    print("HF fail", e)
open("/kaggle/working/hello.txt", "w").write("ok")
