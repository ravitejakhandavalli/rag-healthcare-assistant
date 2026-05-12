package com.example.healthcarerag.api.v1;

import java.time.Instant;
import java.util.UUID;

public record HistoryItemResponse(UUID id, String question, String answer, Instant createdAt) {
}
