FROM python:3.13-bookworm
COPY . /app
RUN pip install --upgrade pip
RUN pip --no-cache-dir install -r /app/requirements.txt
WORKDIR /app
EXPOSE 8000