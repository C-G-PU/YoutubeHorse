#!/bin/bash
export PYTHONPATH=/home/jules/.pyenv/versions/3.12.13/lib/python3.12/site-packages
xvfb-run -a pytest test_ydl_playlist.py
