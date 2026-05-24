# Hugging Face Spaces requires Python 3.10+
FROM python:3.11-slim

# Set up a new user named "user" with user ID 1000
# (Hugging Face Spaces requires this for security)
RUN useradd -m -u 1000 user

# Switch to the "user" user
USER user
ENV PATH="/home/user/.local/bin:$PATH"

# Set the working directory
WORKDIR /app

# Copy requirements first to leverage Docker caching
COPY --chown=user requirements.txt /app/

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code
COPY --chown=user . /app/

# Make the start script executable
RUN chmod +x start.sh

# Hugging Face Spaces expects the app to run on port 7860 (which Streamlit will use)
EXPOSE 7860

# Start both backend and UI
CMD ["./start.sh"]
