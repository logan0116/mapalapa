#!/bin/bash

docker run -it --rm \
    -p 12000:12000 \
    -v ${PWD}/config:/app/config \
    -v ${PWD}/planer:/app \
    -e CONFIG_PATH=/app/config \
    -e CODE_PATH=/app \
    iss/baseenv:v1.11 \
    python3 -m uvicorn app.main:app --host 0.0.0.0 --port 12000
