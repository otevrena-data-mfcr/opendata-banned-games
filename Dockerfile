FROM python:3.10

WORKDIR /app

# install python packages not in the standard library
COPY requirements.txt .
RUN pip install -r requirements.txt

# install the converter package
COPY pyproject.toml .
COPY src/ src/
RUN pip install .

ENV DATA_ROOT=/data

# run
CMD python -m opendata_banned_games
