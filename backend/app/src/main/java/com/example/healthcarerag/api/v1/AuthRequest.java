package com.example.healthcarerag.api.v1;

import io.swagger.v3.oas.annotations.media.Schema;
import jakarta.validation.constraints.Email;
import jakarta.validation.constraints.NotBlank;

public record AuthRequest(
        @Schema(example = "admin@example.com")
        @Email @NotBlank String email,
        @Schema(example = "admin123")
        @NotBlank String password
) {
}
