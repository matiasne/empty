# Use IBM Liberty Runtime as base image
FROM icr.io/appcafe/ibm-semeru-runtimes:open-21-jdk-jammy

# Install Liberty server
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        curl \
        wget \
        unzip \
    && rm -rf /var/lib/apt/lists/*

# Download and install Liberty
ENV LIBERTY_VERSION=23.0.0.11 \
    LIBERTY_HOME=/opt/liberty

RUN mkdir -p ${LIBERTY_HOME} && \
    cd /tmp && \
    wget https://github.com/OpenLiberty/open-liberty/releases/download/${LIBERTY_VERSION}/openliberty-${LIBERTY_VERSION}.zip && \
    unzip -q openliberty-${LIBERTY_VERSION}.zip -d ${LIBERTY_HOME} && \
    rm openliberty-${LIBERTY_VERSION}.zip

# Create Liberty user
RUN useradd -m -u 1001 liberty && \
    chown -R liberty:liberty ${LIBERTY_HOME}

# Set Liberty environment variables
ENV PATH="${LIBERTY_HOME}/bin:${PATH}" \
    LIBERTY_HOME=${LIBERTY_HOME}

# Copy server configuration
COPY liberty/server.xml ${LIBERTY_HOME}/usr/servers/defaultServer/server.xml

# Copy additional configuration files
COPY liberty/jvm.options ${LIBERTY_HOME}/usr/servers/defaultServer/jvm.options 2>/dev/null || true
COPY liberty/bootstrap.properties ${LIBERTY_HOME}/usr/servers/defaultServer/bootstrap.properties 2>/dev/null || true

# Set working directory
WORKDIR ${LIBERTY_HOME}/usr/servers/defaultServer

# Create required directories
RUN mkdir -p apps logs && \
    chown -R liberty:liberty ${LIBERTY_HOME}/usr/servers/defaultServer

# Switch to liberty user
USER liberty

# Install Liberty features
RUN serverUtil feature:install \
    restConnector-2.0 \
    webProfile-9.0 \
    corsFilter-1.0 \
    transportSecurity-1.0 \
    || true

# Expose ports
EXPOSE 9080 9443

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=30s --retries=3 \
    CMD curl -f http://localhost:9080/health || exit 1

# Start Liberty server
CMD ["server", "run", "defaultServer"]
