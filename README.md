# SharePoint JSON Wrapper (Bonzai 2013 POC)

Script attempts to extract data from legacy SharePoint site using NTLM-auth API batch calls, HTML parsing, normalize JSON outputs. (WIP)

# Setup

1. Download folder.
2. Create a `.env` file based on `.env.example`
3. Edit `input/endpoints.json` to add more endpoints for Items(x).

*main.py includes verify=False, only use in secure, internal text environments*

# Run

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python main.py
