from dotenv import load_dotenv
import os

load_dotenv()
vision_key=os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
print("Vision key:",vision_key)