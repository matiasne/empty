package com.bank.migration.api;

import java.io.IOException;
import java.io.PrintWriter;
import javax.servlet.annotation.WebServlet;
import javax.servlet.http.HttpServlet;
import javax.servlet.http.HttpServletRequest;
import javax.servlet.http.HttpServletResponse;

/**
 * Health Check Servlet for Liberty Server
 */
@WebServlet(urlPatterns = {"/health"}, loadOnStartup = 0)
public class HealthCheckServlet extends HttpServlet {
    private static final long serialVersionUID = 1L;

    @Override
    protected void doGet(HttpServletRequest request, HttpServletResponse response)
            throws IOException {
        response.setContentType("application/json");
        response.setCharacterEncoding("UTF-8");
        response.setStatus(HttpServletResponse.SC_OK);

        try (PrintWriter writer = response.getWriter()) {
            long uptime = getServerUptime();
            String health = buildHealthResponse(uptime);
            writer.print(health);
            writer.flush();
        }
    }

    /**
     * Build health check JSON response
     */
    private String buildHealthResponse(long uptime) {
        Runtime runtime = Runtime.getRuntime();
        long totalMemory = runtime.totalMemory();
        long freeMemory = runtime.freeMemory();
        long usedMemory = totalMemory - freeMemory;
        long maxMemory = runtime.maxMemory();

        return String.format(
            "{" +
            "\"status\":\"UP\"," +
            "\"service\":\"Bank Application API\"," +
            "\"version\":\"1.0.0\"," +
            "\"timestamp\":\"%d\"," +
            "\"uptime\":%d," +
            "\"memory\":{" +
            "\"total\":%d," +
            "\"used\":%d," +
            "\"free\":%d," +
            "\"max\":%d" +
            "}," +
            "\"jvm\":{" +
            "\"name\":\"%s\"," +
            "\"version\":\"%s\"," +
            "\"vendor\":\"%s\"" +
            "}" +
            "}",
            System.currentTimeMillis(),
            uptime,
            totalMemory,
            usedMemory,
            freeMemory,
            maxMemory,
            System.getProperty("java.vm.name"),
            System.getProperty("java.version"),
            System.getProperty("java.vm.vendor")
        );
    }

    /**
     * Get server uptime in milliseconds
     */
    private long getServerUptime() {
        // Get the startup time from the servlet context if available
        Long startTime = (Long) getServletContext().getAttribute("liberty.startup.time");
        if (startTime != null) {
            return System.currentTimeMillis() - startTime;
        }
        // Fallback to runtime uptime
        return System.currentTimeMillis();
    }
}
