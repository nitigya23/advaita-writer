import requests

url = 'https://api.github.com/repos/nitigya23/advaita-writer/actions/runs'
r = requests.get(url)
if r.status_code == 200:
    runs = r.json().get('workflow_runs', [])
    print(f'Total workflow runs found: {len(runs)}')
    for run in runs[:10]:
        print(f"Run #{run['run_number']}: Event={run['event']} | Status={run['status']} | Conclusion={run['conclusion']} | Time={run['created_at']}")
else:
    print('GitHub API error:', r.status_code, r.text)
