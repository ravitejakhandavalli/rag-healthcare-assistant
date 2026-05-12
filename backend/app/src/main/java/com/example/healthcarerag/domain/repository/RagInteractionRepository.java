package com.example.healthcarerag.domain.repository;

import com.example.healthcarerag.domain.model.RagInteraction;
import java.util.List;
import java.util.Optional;
import java.util.UUID;
import org.springframework.data.jpa.repository.JpaRepository;

public interface RagInteractionRepository extends JpaRepository<RagInteraction, UUID> {
    List<RagInteraction> findByUserEmailOrderByCreatedAtDesc(String email);

    Optional<RagInteraction> findByIdAndUserEmail(UUID id, String email);
}
