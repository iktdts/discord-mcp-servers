# Use an official Python runtime as a parent image
FROM python:3.13-slim

# Set the working directory in the container
WORKDIR /app

# Copy the requirements file for the search server
COPY servers/search/requirements.txt .

# Install any needed packages specified in requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy the Search server code into the container
# Copy the Search server code into the container
COPY servers/search/server.py .
COPY servers/search/.env .

# Create a non-root user
RUN useradd -m -u 1000 mcpuser && chown -R mcpuser:mcpuser /app
USER mcpuser

# Make SEARCH_MCP_SERVER_PORT available
EXPOSE 6700

# Define environment variables
ENV PYTHONUNBUFFERED 1
ENV SEARCH_MCP_SERVER_PORT=6700

# Run server.py when the container launches
CMD ["python", "server.py", "--host", "0.0.0.0", "--port", "6700"]
