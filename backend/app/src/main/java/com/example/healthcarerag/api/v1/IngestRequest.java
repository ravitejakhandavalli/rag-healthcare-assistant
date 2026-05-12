package com.example.healthcarerag.api.v1;

import io.swagger.v3.oas.annotations.media.Schema;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;

public record IngestRequest(
        @Schema(example = "Metformin prescribing guide")
        @NotBlank @Size(max = 240) String title,
        @Schema(example = "Source document content to index for retrieval.")
        @NotBlank String content
) {
}
