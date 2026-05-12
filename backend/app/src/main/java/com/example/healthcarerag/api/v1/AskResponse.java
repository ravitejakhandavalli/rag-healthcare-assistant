package com.example.healthcarerag.api.v1;

import java.time.Instant;
import java.util.UUID;

public record AskResponse(UUID id, String answer, Instant createdAt) {
}
