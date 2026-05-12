package com.example.healthcarerag.api.v1;

import java.time.Instant;

public record HealthResponse(String status, String apiVersion, Instant timestamp) {
}
