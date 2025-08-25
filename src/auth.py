import os
import sys
import pathlib
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ["https://www.googleapis.com/auth/drive.readonly"]
CREDENTIALS_DIR = pathlib.Path("/Users/vchordia/credentials")
CREDENTIALS_DIR.mkdir(exist_ok=True)
CREDENTIALS_PATH = pathlib.Path(
    os.environ.get("MCP_GDRIVE_CREDENTIALS", CREDENTIALS_DIR / ".gdrive-server-credentials.json")
)
KEYS_PATH = pathlib.Path(
    os.environ.get("GOOGLE_APPLICATION_CREDENTIALS", CREDENTIALS_DIR / "gcp-oauth.keys.json")
)


def authenticate_and_save_credentials():
    if not KEYS_PATH.exists():
        print("Missing OAuth keys JSON at:", KEYS_PATH)
        sys.exit(1)
    flow = InstalledAppFlow.from_client_secrets_file(str(KEYS_PATH), SCOPES)
    creds = flow.run_local_server(port=0)
    CREDENTIALS_PATH.write_text(creds.to_json())
    print("Credentials saved:", CREDENTIALS_PATH)


def load_credentials():
    if not CREDENTIALS_PATH.exists():
        print("Run with 'auth' first")
        sys.exit(1)
    creds = Credentials.from_authorized_user_file(str(CREDENTIALS_PATH), SCOPES)
    return creds


