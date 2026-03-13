#!/bin/bash

# Build script for Liberty API Proxy Application
set -e

echo "Building Bank Application API Proxy for Liberty JVM Server..."

# Check if Maven is installed
if ! command -v mvn &> /dev/null; then
    echo "Error: Maven is not installed. Please install Maven first."
    exit 1
fi

cd "$(dirname "$0")" || exit 1

# Clean previous builds
echo "Cleaning previous builds..."
mvn clean

# Compile and package the application
echo "Building WAR package..."
mvn -DskipTests=true \
    -Dmaven.javadoc.skip=true \
    package

# Create apps directory if it doesn't exist
mkdir -p apps

# Copy the built WAR to apps directory
if [ -f "target/api.war" ]; then
    echo "Copying WAR to apps directory..."
    cp target/api.war apps/api.war
    echo "Build successful! WAR file: apps/api.war"
else
    echo "Error: WAR file not found in target directory"
    exit 1
fi

echo "Build completed successfully!"
