package com.example.healthcarerag.api.v1;

import com.example.healthcarerag.domain.model.IngestStatus;
import java.time.Instant;
import java.util.UUID;

public record IngestResponse(UUID id, IngestStatus status, Instant createdAt) {
}
