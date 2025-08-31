import sys
import os

# Add your app's directory to the Python path
path = '/home/pdfmergerme/mysite'
if path not in sys.path:
    sys.path.insert(0, path)

# Import the Flask app
from app import app as application