package com.example.healthcarerag.api.v1;

import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import java.time.Instant;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@Tag(name = "Health")
@RestController
@RequestMapping("/api/v1/health")
public class HealthController {

    private final String apiVersion;

    public HealthController(@Value("${app.api-version}") String apiVersion) {
        this.apiVersion = apiVersion;
    }

    @Operation(summary = "Get API health status")
    @GetMapping
    public HealthResponse health() {
        return new HealthResponse("UP", apiVersion, Instant.now());
    }
}
