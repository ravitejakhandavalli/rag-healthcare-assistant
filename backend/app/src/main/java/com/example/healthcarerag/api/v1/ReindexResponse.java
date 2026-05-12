package com.example.healthcarerag.api.v1;

import java.time.Instant;
import java.util.UUID;

public record ReindexResponse(UUID jobId, String status, String requestedBy, Instant requestedAt) {
}
