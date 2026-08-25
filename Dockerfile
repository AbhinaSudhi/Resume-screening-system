FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Build the demo dataset at image build time so the container is
# self-contained out of the box.
RUN python data/generate_demo_dataset.py && \
    python data/make_sample_formats.py

EXPOSE 5001
ENV PORT=5001

CMD ["gunicorn", "--chdir", "app", "--bind", "0.0.0.0:5001", "app:app"]
