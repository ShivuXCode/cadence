FROM python:3.11-slim

RUN useradd -m -u 1000 user
USER user

ENV HOME=/home/user \
    PATH="/home/user/.local/bin:$PATH" \
    HF_HOME=/home/user/.cache/huggingface \
    STREAMLIT_BROWSER_GATHER_USAGE_STATS=false \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /home/user/app

COPY --chown=user requirements.txt .
RUN pip install --no-cache-dir --user --index-url https://download.pytorch.org/whl/cpu torch && \
    grep -v '^torch' requirements.txt > /tmp/reqs.txt && \
    pip install --no-cache-dir --user -r /tmp/reqs.txt && \
    rm /tmp/reqs.txt

COPY --chown=user .streamlit ./.streamlit
COPY --chown=user app.py train_model.py foodwise_model.joblib train.csv ./

EXPOSE 7860

CMD ["streamlit", "run", "app.py", "--server.port=7860", "--server.address=0.0.0.0", "--server.headless=true"]
