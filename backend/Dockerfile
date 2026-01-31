FROM python:3.13-slim

WORKDIR /app

RUN pip install uv

COPY requirements.txt ./
RUN uv pip install --system -r requirements.txt

COPY . .

RUN mkdir -p /app/uploads

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
