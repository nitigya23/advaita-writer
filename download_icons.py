import os
import urllib.request

icons = {
    "brain": "https://img.icons8.com/ios/100/1B6B5C/brain.png",
    "briefcase": "https://img.icons8.com/ios/100/1B6B5C/briefcase.png",
    "bar-chart": "https://img.icons8.com/ios/100/1B6B5C/bar-chart.png",
    "lightbulb": "https://img.icons8.com/ios/100/1B6B5C/idea.png"
}

os.makedirs("icons", exist_ok=True)
for name, url in icons.items():
    dest = f"icons/{name}.png"
    if not os.path.exists(dest):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req) as response:
                with open(dest, "wb") as f:
                    f.write(response.read())
            print(f"Downloaded {dest}")
        except Exception as e:
            print(f"Failed {dest}: {e}")
