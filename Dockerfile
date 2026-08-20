FROM python:3.10

WORKDIR /app

# install python packages not in the standard library
COPY requirements.txt .
RUN pip install -r requirements.txt

# copy python source code
COPY src/ .

ENV DATA_ROOT=/data

# run
CMD python ./main.py