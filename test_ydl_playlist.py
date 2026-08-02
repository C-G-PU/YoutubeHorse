import os
import time
from unittest.mock import MagicMock
import main
import customtkinter as ctk

# Disable actual GUI mainloop
main.YouTubeDownloaderApp.mainloop = MagicMock()

app = main.YouTubeDownloaderApp()
print("App loaded")
