ARG BUILD_FROM
FROM ${BUILD_FROM}

# Install ffmpeg and python dependencies
RUN apk add --no-cache \
    python3 \
    py3-pip \
    ffmpeg

# Create working directory
WORKDIR /app

# Copy requirements and install Python dependencies
COPY requirements.txt /app/
RUN pip3 install --no-cache-dir --break-system-packages -r /app/requirements.txt

# Copy application code
COPY bot.py /app/
COPY run.sh /

# Make run script executable
RUN chmod a+x /run.sh

CMD [ "/run.sh" ]
