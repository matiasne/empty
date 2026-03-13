#!/bin/bash

# Setup script for Liberty JVM Server
set -e

echo "Setting up Liberty JVM Server for Bank Application Migration API..."

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LIBERTY_HOME="${LIBERTY_HOME:-/opt/liberty}"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

print_info() {
    echo -e "${YELLOW}ℹ $1${NC}"
}

# Check Java is installed
if ! command -v java &> /dev/null; then
    print_error "Java is not installed. Please install Java 11 or higher."
    exit 1
fi

JAVA_VERSION=$(java -version 2>&1 | grep -oP 'version "\K[^"]+')
print_success "Found Java version: $JAVA_VERSION"

# Create Liberty directory structure
print_info "Creating Liberty directory structure..."
mkdir -p "$SCRIPT_DIR/apps"
mkdir -p "$SCRIPT_DIR/logs"
mkdir -p "$SCRIPT_DIR/workarea"

# Copy configuration files
print_info "Copying configuration files..."
[ -f "$SCRIPT_DIR/server.xml" ] && print_success "server.xml found"
[ -f "$SCRIPT_DIR/jvm.options" ] && print_success "jvm.options found"
[ -f "$SCRIPT_DIR/bootstrap.properties" ] && print_success "bootstrap.properties found"

# Set permissions
print_info "Setting file permissions..."
chmod +x "$SCRIPT_DIR/build.sh" 2>/dev/null || true
chmod +x "$SCRIPT_DIR/setup.sh" 2>/dev/null || true
chmod -R 755 "$SCRIPT_DIR" 2>/dev/null || true

print_success "Liberty JVM Server setup completed!"

echo ""
echo "Next steps:"
echo "1. Build the API proxy application:"
echo "   ./liberty/build.sh"
echo ""
echo "2. Start Liberty server (Docker):"
echo "   docker-compose up --build liberty"
echo ""
echo "3. Test the API:"
echo "   curl http://localhost:9080/health"
echo ""
echo "For more information, see liberty/README.md"
