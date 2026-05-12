package com.example.healthcarerag.api.v1;

import io.swagger.v3.oas.annotations.media.Schema;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;

public record AskRequest(
        @Schema(example = "What are the contraindications for metformin?")
        @NotBlank @Size(max = 4000) String question
) {
}
