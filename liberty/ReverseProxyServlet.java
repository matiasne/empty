package com.bank.migration.api;

import java.io.*;
import java.net.HttpURLConnection;
import java.net.URL;
import java.util.Enumeration;
import javax.servlet.ServletException;
import javax.servlet.annotation.WebServlet;
import javax.servlet.http.HttpServlet;
import javax.servlet.http.HttpServletRequest;
import javax.servlet.http.HttpServletResponse;

/**
 * Reverse Proxy Servlet for forwarding requests to backend FastAPI server
 */
@WebServlet(urlPatterns = {"/api/*"}, loadOnStartup = 1)
public class ReverseProxyServlet extends HttpServlet {
    private static final long serialVersionUID = 1L;
    
    // Backend API configuration
    private static final String BACKEND_HOST = "localhost";
    private static final int BACKEND_PORT = 8000;
    private static final String BACKEND_PROTOCOL = "http";
    
    @Override
    protected void doGet(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {
        forwardRequest(request, response, "GET");
    }

    @Override
    protected void doPost(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {
        forwardRequest(request, response, "POST");
    }

    @Override
    protected void doPut(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {
        forwardRequest(request, response, "PUT");
    }

    @Override
    protected void doDelete(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {
        forwardRequest(request, response, "DELETE");
    }

    @Override
    protected void doOptions(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {
        // Handle CORS preflight requests
        response.setStatus(HttpServletResponse.SC_OK);
        response.setHeader("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, PATCH, OPTIONS");
        response.setHeader("Access-Control-Allow-Headers", "Content-Type, Authorization, Accept, X-Requested-With");
        response.setHeader("Access-Control-Allow-Credentials", "true");
    }

    @Override
    protected void doPatch(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {
        forwardRequest(request, response, "PATCH");
    }

    /**
     * Forward the request to the backend API
     */
    private void forwardRequest(HttpServletRequest request, HttpServletResponse response, String method)
            throws IOException {
        
        // Build the backend URL
        String pathInfo = request.getPathInfo();
        String queryString = request.getQueryString();
        
        String backendUrl = String.format("%s://%s:%d%s",
                BACKEND_PROTOCOL,
                BACKEND_HOST,
                BACKEND_PORT,
                pathInfo != null ? pathInfo : "/");
        
        if (queryString != null && !queryString.isEmpty()) {
            backendUrl += "?" + queryString;
        }

        try {
            // Create connection to backend
            URL url = new URL(backendUrl);
            HttpURLConnection connection = (HttpURLConnection) url.openConnection();
            connection.setRequestMethod(method);
            connection.setConnectTimeout(5000);
            connection.setReadTimeout(5000);

            // Copy headers from request
            Enumeration<String> headerNames = request.getHeaderNames();
            while (headerNames.hasMoreElements()) {
                String headerName = headerNames.nextElement();
                String headerValue = request.getHeader(headerName);
                
                // Skip hop-by-hop headers
                if (!isHopByHopHeader(headerName)) {
                    connection.setRequestProperty(headerName, headerValue);
                }
            }

            // Handle request body for POST, PUT, PATCH
            if ("POST".equals(method) || "PUT".equals(method) || "PATCH".equals(method)) {
                connection.setDoOutput(true);
                
                String contentType = request.getContentType();
                if (contentType != null) {
                    connection.setRequestProperty("Content-Type", contentType);
                }

                try (InputStream requestInput = request.getInputStream();
                     OutputStream connectionOutput = connection.getOutputStream()) {
                    byte[] buffer = new byte[1024];
                    int bytesRead;
                    while ((bytesRead = requestInput.read(buffer)) != -1) {
                        connectionOutput.write(buffer, 0, bytesRead);
                    }
                    connectionOutput.flush();
                }
            }

            // Get response status and copy response
            int responseCode = connection.getResponseCode();
            response.setStatus(responseCode);

            // Copy response headers
            for (String headerName : connection.getHeaderFields().keySet()) {
                if (headerName != null && !isHopByHopHeader(headerName)) {
                    String headerValue = connection.getHeaderField(headerName);
                    response.setHeader(headerName, headerValue);
                }
            }

            // Set CORS headers
            response.setHeader("Access-Control-Allow-Origin", "*");
            response.setHeader("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, PATCH, OPTIONS");
            response.setHeader("Access-Control-Allow-Headers", "Content-Type, Authorization, Accept, X-Requested-With");
            response.setHeader("Access-Control-Allow-Credentials", "true");

            // Copy response body
            try (InputStream responseInput = connection.getInputStream();
                 OutputStream responseOutput = response.getOutputStream()) {
                byte[] buffer = new byte[1024];
                int bytesRead;
                while ((bytesRead = responseInput.read(buffer)) != -1) {
                    responseOutput.write(buffer, 0, bytesRead);
                }
                responseOutput.flush();
            } catch (IOException e) {
                // Handle error responses
                if (connection.getErrorStream() != null) {
                    try (InputStream errorInput = connection.getErrorStream();
                         OutputStream responseOutput = response.getOutputStream()) {
                        byte[] buffer = new byte[1024];
                        int bytesRead;
                        while ((bytesRead = errorInput.read(buffer)) != -1) {
                            responseOutput.write(buffer, 0, bytesRead);
                        }
                        responseOutput.flush();
                    }
                }
            }

            connection.disconnect();

        } catch (Exception e) {
            response.setStatus(HttpServletResponse.SC_BAD_GATEWAY);
            response.setContentType("application/json");
            response.getWriter().write("{\"error\": \"Backend service unavailable\"}");
            getServletContext().log("Error forwarding request to backend: " + backendUrl, e);
        }
    }

    /**
     * Check if header is a hop-by-hop header
     */
    private boolean isHopByHopHeader(String headerName) {
        String lowerCaseHeaderName = headerName.toLowerCase();
        return lowerCaseHeaderName.equals("connection") ||
               lowerCaseHeaderName.equals("keep-alive") ||
               lowerCaseHeaderName.equals("proxy-authenticate") ||
               lowerCaseHeaderName.equals("proxy-authorization") ||
               lowerCaseHeaderName.equals("te") ||
               lowerCaseHeaderName.equals("trailers") ||
               lowerCaseHeaderName.equals("transfer-encoding") ||
               lowerCaseHeaderName.equals("upgrade") ||
               lowerCaseHeaderName.equals("content-length");
    }
}
