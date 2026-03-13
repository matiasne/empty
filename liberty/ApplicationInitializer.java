package com.bank.migration.api;

import javax.servlet.ServletContextEvent;
import javax.servlet.ServletContextListener;
import javax.servlet.annotation.WebListener;
import java.util.logging.Logger;

/**
 * Application Context Initializer for Liberty Server
 * Initializes the application on startup
 */
@WebListener
public class ApplicationInitializer implements ServletContextListener {
    private static final Logger LOG = Logger.getLogger(ApplicationInitializer.class.getName());

    @Override
    public void contextInitialized(ServletContextEvent sce) {
        long startTime = System.currentTimeMillis();
        
        LOG.info("============================================================");
        LOG.info("Initializing Bank Application API Proxy");
        LOG.info("============================================================");

        try {
            // Store startup time in servlet context
            sce.getServletContext().setAttribute("liberty.startup.time", startTime);

            // Log application information
            String appName = getEnvironmentVariable("APP_NAME", "Bank Application Migration");
            String appVersion = getEnvironmentVariable("APP_VERSION", "1.0.0");
            String apiHost = getEnvironmentVariable("API_HOST", "localhost");
            String apiPort = getEnvironmentVariable("API_PORT", "8000");

            LOG.info("Application Name: " + appName);
            LOG.info("Version: " + appVersion);
            LOG.info("Backend API: http://" + apiHost + ":" + apiPort);

            // Initialize backend connection settings
            String backendUrl = "http://" + apiHost + ":" + apiPort;
            sce.getServletContext().setAttribute("backend.url", backendUrl);

            LOG.info("Backend URL configured: " + backendUrl);

            // Log feature information
            logFeatures();

            // Initialize CORS settings
            initializeCORSSettings(sce);

            LOG.info("============================================================");
            LOG.info("Application initialization completed successfully");
            LOG.info("============================================================");

        } catch (Exception e) {
            LOG.severe("Error during application initialization: " + e.getMessage());
            e.printStackTrace();
            throw new RuntimeException("Failed to initialize application", e);
        }
    }

    @Override
    public void contextDestroyed(ServletContextEvent sce) {
        LOG.info("Application shutting down...");
        // Cleanup resources if needed
    }

    /**
     * Get environment variable with fallback
     */
    private String getEnvironmentVariable(String name, String defaultValue) {
        String value = System.getenv(name);
        if (value == null || value.isEmpty()) {
            value = System.getProperty(name, defaultValue);
        }
        return value;
    }

    /**
     * Log enabled features
     */
    private void logFeatures() {
        LOG.info("Enabled Features:");
        LOG.info("  - REST Connector 2.0");
        LOG.info("  - Web Profile 9.0");
        LOG.info("  - CORS Filter 1.0");
        LOG.info("  - Transport Security 1.0");
        LOG.info("  - Java Servlet 5.0");
        LOG.info("  - Jakarta EE 9.0 API");
    }

    /**
     * Initialize CORS settings
     */
    private void initializeCORSSettings(ServletContextEvent sce) {
        String corsOrigins = getEnvironmentVariable("CORS_ORIGINS", 
            "http://localhost:3000,http://localhost:3001");
        
        LOG.info("CORS Origins: " + corsOrigins);
        sce.getServletContext().setAttribute("cors.origins", corsOrigins);

        String[] origins = corsOrigins.split(",");
        LOG.info("Number of allowed origins: " + origins.length);
    }
}
